---
title: Single Agent Loop Kit
summary: Anthropic 的參考實作：以 eval 量測，把多 subagent 系統逐步收斂成單一 agent loop
discovered: 2026-10-28
repo: anthropics/single-agent-loop-kit
tags: [python, ai, dev-tools, experimental, learning]
rating: 可參考
source: 其他
---
# Single Agent Loop Kit

## 📌 項目簡介

Single Agent Loop Kit 是 Anthropic 釋出的參考實作，搭配文章〈Building agents: When to fold subagents into your main agent loop〉。對象是「router 或 orchestrator 加上多個專職 subagent」的多代理系統，目標是逐步收斂成一個 agent loop，按需載入 skills 與 tools。多代理架構拆得太細時，會多出路由成本、handoff 時遺失資訊與浪費 token；但改成單一 loop 也不一定比較好。這個 kit 不預設結論：每次改動前後都跑同一套 eval，數字證明替代方案撐得住，才拿掉那個 subagent。核心是一個 Claude Code skill，另附輔助腳本、參考 loop 與可執行的範例。README 開頭就聲明：這是參考實作，不維護、不接受貢獻。

## ✨ 主要功能

- **核心特色**：
  - 三段式方法：Measure（沿用既有 eval、補缺口，沒有就協助從零建立約十個任務，先替現況打分）、Combine（合併總是一起執行的 subagent）、Fold（其餘 subagent 逐一轉成主 agent 的 skill 加 tools 並比較）。
  - 審計後替每個 subagent 給出判定：fold、merge、call as a tool、keep 四選一。值得保留獨立 context 的，改成以 tool 呼叫並回傳結構化結果。
  - 固定的確認點：審計後、任何付費執行前（附 token 估算）、baseline 後、每次改動後都會停下來，說明發現、建議與一個問題。
  - 不綁框架：skill 直接讀 repo 裡的編排程式碼，筆記存在專案的 `single-loop/` 目錄。
- **技術亮點**：
  - `SKILL.md` 只當入口，每次只指向一個步驟檔（`00-audit` 到 `05-upkeep`），控制 context 用量。
  - 輔助腳本：`coupling_map.py` 從 trace 匯出找出哪些 subagent 承載流量、哪些總是一起跑；`compare.py` 並排比較兩次 eval 的完成率、延遲、模型呼叫數、token 與成本；`chain_coverage.py` 確認 eval 涵蓋生產環境的每條 subagent 鏈；`estimate.py` 依已量測的執行估算下一次的 token 用量。
  - `reference_loop/loop.py` 是精簡的單一 agent loop，含平行 tool 批次、按需載入 skill、tool search、預算控制、寫入閘門與選用的 verifier。
  - 與 Claude Code 既有指令分工：建 eval 用 `/claude-api build-eval`，調整描述用 `/claude-api hillclimb`，另用到 `prompt-audit`、`cost-optimize`、`/skill-creator`、`/skill-doctor`。範例的 eval 結果格式與 `build-eval` 相容。
- **使用方式**：把 `skill/` 複製到自己 agent repo 的 `.claude/skills/single-agent-loop`，在 Claude Code 說「Run the single-agent-loop skill.」。先檢查審計結果與各 subagent 的判定，修正後再讓它逐項執行計畫。

## 🎯 使用場景

- **適用情況**：
  - 已有 router 加多個 subagent 的系統，懷疑架構拆得太細。
  - 想用數據而不是直覺評估架構重構值不值得。
  - 需要替 agent 系統補建端到端 eval。
- **目標用戶**：維運多代理系統的 AI 應用工程師與架構師；負責 agent 系統 prompt 與 eval 的平台團隊。
- **實際應用**：
  - `examples/support-desk` 是一個 router 加六個 subagent 的客服 agent，每個 subagent 都有已知的正確答案。照 `RUNBOOK.md` 操作，可以看完審計、fold 與前後比較的完整流程。
  - `example-run/` 收錄兩次真實模型執行紀錄：12 個任務的 baseline 加 returns fold，以及 17 個任務的 baseline 加 diagnostics 改成 tool 呼叫。紀錄中的量測結果與結論已經移除，要自己用 `compare.py` 從紀錄印出。

## ⚖️ 優劣分析

**優點**

- 方法清楚務實：不主張單一 loop 一定比較好，一次只改一個變因，由 eval 決定去留。
- 付費執行前一律詢問並附 token 估算，避免 eval 成本失控。
- 可離線驗證：`KIT_MODEL=fake` 的 smoke run 與單元測試都不需要 API key。
- 誠實揭露驗證範圍：README 明列哪些步驟真的跑過真實模型，哪些只做離線檢查。
- 附團隊分工建議：一個小團隊擁有 system prompt 與共用 eval，各領域團隊擁有自己的 skill。

**限制**

- 不維護、不接受貢獻：issue 與 PR 沒有人看，只適合 fork 後自己調整。repo 只有一個初始 commit，沒有 release。
- 真實驗證有限：只有一個人、一個模型、兩次執行。merge 與 upkeep 步驟、範例完成後的 `single_loop/` 版本、從沒有 eval 起步、套用到範例以外的系統，都沒有在真實模型上跑過。skill 的措辭在第二次執行後又改過，還沒有 session 走過新版步驟。
- 範例紀錄的限制也寫得很清楚：每個版本只跑兩次，一次翻盤就讓單一任務的結果變動一半。
- 綁 Claude Code：多個步驟交給 Claude Code 的指令與 plugin 處理。範例與參考 loop 用 `anthropic` SDK 呼叫 Claude。
- 有前提條件：要能在非生產環境對系統送測試請求，也要有人能定義常見請求的正確結果。兩者缺一就無法打分。
- eval 有成本：任務數、重複次數與版本數相乘，每次都會呼叫模型。

**替代方案**

- README 沒有列出直接對標的工具。推論：可以從一開始就用 Claude Agent SDK 寫單一 loop，或用一般的 LLM eval 框架自建前後比較流程。
- 不需要這個 kit 的情況，README 也寫明了：還沒有 subagent 時，直接從單一 loop 起步，參考 `reference_loop/loop.py` 即可；subagent 確實需要獨立 context（全新 context 的平行研究、獨立驗證、讀取量遠大於主 agent 所需的工作）時，保留它。

## 🛠️ 項目支援

- **安裝方式**：
  - `git clone` 後複製 `skill/` 目錄到自己的 repo，不需要安裝套件。
  - 免費的 smoke test：在 `examples/support-desk` 執行 `KIT_MODEL=fake python3 evals/run_eval.py --variant smoke`，跑完 19 個任務，確認流程可運作，不計分。
  - 真實執行需要 `anthropic` 套件，並用 `KIT_MODEL` 指定模型 id。
- **文檔品質**：佳。README 涵蓋方法、十分鐘試用、套用流程、檔案清單、成本說明、驗證範圍與不適用情境；範例附 `RUNBOOK.md` 與執行紀錄，紀錄裡也寫明「這次執行沒有證明什麼」。
- **社群活躍度**：官方定位為一次性參考實作，發布後沒有新 commit，也不提供後續維護。
- **授權條款**：Apache-2.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 審計、baseline、合併、fold、as-tool、維護都有步驟與腳本 |
| 易用性 | 4 | 有可離線執行的範例；套用到自己系統要先備好測試環境與正確答案 |
| 文檔品質 | 5 | 清楚，並坦白揭露驗證範圍與限制 |
| 社群活躍度 | 1 | 官方明言不維護、不接受貢獻 |
| 長期前景 | 2 | 方法論有長期參考價值，程式本身不會更新 |

- **推薦指數**：可參考。方法論與參考 loop 的價值高，適合已有多代理系統、正在考慮收斂架構的團隊至少走一遍審計與 baseline；但真實驗證有限，又不維護，不適合當長期依賴的工具。
- **適合對象**：已有多代理系統的團隊；正要設計新 agent 的開發者則讀 `reference_loop/loop.py` 與配套文章即可，不必跑整套流程。

## 🔗 參考來源

- [GitHub repo](https://github.com/anthropics/single-agent-loop-kit)
- [README](https://github.com/anthropics/single-agent-loop-kit#readme)
- [配套文章：Building agents: When to fold subagents into your main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)
- [support-desk 範例的 RUNBOOK](https://github.com/anthropics/single-agent-loop-kit/blob/release/examples/support-desk/RUNBOOK.md)
- [example-run 說明](https://github.com/anthropics/single-agent-loop-kit/blob/release/examples/support-desk/example-run/README.md)
- [reference_loop/loop.py](https://github.com/anthropics/single-agent-loop-kit/blob/release/reference_loop/loop.py)
