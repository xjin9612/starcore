---
title: Agency Agents
summary: 兩百多個附人格、流程與交付物的 AI agent 提示詞，可安裝到 Claude Code、Cursor 等十多種工具
discovered: 2026-03-11
repo: msitarzewski/agency-agents
tags: [multi-lang, agent-skills, ai, resources, dev-tools]
rating: 可參考
source: 其他
---
# Agency Agents

## 📌 項目簡介

Agency Agents（README 稱為 The Agency）是一套 AI agent 角色定義集，起源於 Reddit 上的一串討論。每個 agent 是一份 Markdown 檔，寫明身分、核心任務、強制規則、交付物範例、工作流程、溝通風格與成功指標。本質上是一組結構化的 system prompt：注入 AI 編碼助手後，把泛用的模型導向特定角色，例如需要 API 設計時用 Backend Architect，需要驗收時用 Reality Checker。目前收錄兩百多個 agent，分屬工程、設計、行銷、銷售、測試、資安、遊戲開發、醫療、GIS 等近二十個部門。

## ✨ 主要功能

- **核心特色**：
  - 部門齊全：除了工程與設計，還有行銷、付費廣告、銷售、財務、學術、研究，以及 Unity、Unreal、Godot、Blender、Roblox 等遊戲引擎專屬角色。
  - 每份 agent 檔骨架一致：YAML 欄位（`name`、`description`、`color`、`emoji`、`vibe`）之後，依序是身分與記憶、核心任務、強制規則、技術交付物、工作流程、溝通風格、成功指標。
  - `strategy/` 收錄多 agent 協作流程 NEXUS，分 Full、Sprint、Micro 三種規模；`examples/` 有 MVP、landing page 等工作流程範例。
- **技術亮點**：
  - 工程類 agent 把要求嵌進任務本身，例如 Frontend Developer 的任務寫著「Default requirement：無障礙與 mobile-first」，讓模型把它當成任務的一部分，而不是額外限制。
  - 測試類 agent 採對抗式寫法：Evidence Collector 的性格是「fantasy-allergic」，預設每次至少找出 3 到 5 個問題，並列出「AUTOMATIC FAIL」觸發條件，用來壓制模型附和的傾向。
  - 溝通風格用範例句校準，成功指標寫成數字（例如 Lighthouse 90 分以上），讓模型產出時有具體門檻。
  - `scripts/convert.sh` 把同一份定義轉成各工具的格式：Cursor 的 `.mdc`、Aider 的 `CONVENTIONS.md`、Windsurf 的 `.windsurfrules`、Codex 的 TOML、Kimi Code 的 YAML，以及 Antigravity、Osaurus 等用的 `SKILL.md`。
  - Hermes 版改用一個路由 plugin，啟動時只暴露搜尋、載入等少數工具，agent 內容按需讀取。
- **使用方式**：
  - Claude Code 與 GitHub Copilot 直接讀 `.md`，執行 `./scripts/install.sh --tool claude-code` 即可。
  - 其他工具先跑 `convert.sh` 產生格式檔，再跑 `install.sh`；安裝程式會偵測本機已裝的工具，並可用 `--division`、`--agent` 只裝部分角色。
  - 作者另做了桌面 App（macOS、Windows、Linux），可瀏覽目錄、點選安裝並自動更新。
  - 裝好後在對話中指定角色，例如「用 Frontend Developer 幫我 review 這個 React 元件」。

## 🎯 使用場景

- **適用情況**：
  - 想讓 AI 編碼助手在特定領域（資安、效能、架構）用固定的流程與標準回答。
  - 團隊想統一 AI 輔助產出的格式，例如統一的 QA 報告模板。
  - 寫自己的 agent 或 skill 時，需要可以參考的結構與寫法。
- **目標用戶**：使用 Claude Code、Cursor、Codex、Copilot 等工具的開發者；也包含想用結構化 prompt 驅動 AI 的行銷、產品、設計人員。
- **實際應用**：
  - 先用 Frontend Developer 或 Backend Architect 寫程式，再切到 Reality Checker 或 API Tester 審查。測試角色刻意挑戰工程角色的產出。
  - 借用測試類 agent 的報告模板（問題、證據、優先順序），放進自己的 code review 或 QA 流程。

## ⚖️ 優劣分析

**優點**

- 覆蓋面廣，工程以外的角色也多，遊戲引擎與特定產業角色少見。
- 多工具支援完整：一份定義轉成十多種工具的格式，安裝程式能偵測工具、挑部門、平行處理。
- 結構一致，寫法有明確的設計手法（任務內嵌要求、對抗式測試角色、範例句、量化指標），適合當作寫 prompt 的教材。
- 專案活躍：上百名貢獻者，CI 檢查 agent 格式、部門清單與安裝流程。
- MIT 授權，可商用與修改。

**限制**

- 數量多、品質不一。例如 Frontend Developer 的核心任務第一段是「Editor Integration Engineering」（編輯器擴充、WebSocket 橋接），與角色描述無關，推論是合併貢獻時混入的內容。
- 部分測試 agent 假設有 `qa-playwright-capture.sh` 這類腳本，repo 裡沒有提供，要自己改流程中的指令。
- 沒有效果評測：repo 的檢查針對格式與轉換輸出，沒有量測 agent 是否讓產出變好。「Battle-tested」是 README 的宣稱，未實測。
- 選角色靠使用者自己判斷。除了 Hermes 的路由 plugin 與 NEXUS 文件，沒有通用的自動選角機制。
- 全部安裝會增加選擇負擔，也佔用工具的 agent 清單。README 提到 OpenCode 只會載入約 119 個 agent，建議用 `--division` 只裝需要的部門。
- 沒有發布版本，更新方式是拉最新的 main 或用桌面 App 更新，難以鎖定特定版本。
- 效果取決於底層模型，prompt 寫得再細也不會突破模型能力。

**替代方案**

- **自己寫 agent 定義或 AGENTS.md**：最貼合專案，但要花時間從零寫。
- **wshobson/agents**：同樣一份 Markdown 轉成多種工具的格式，以 plugin 組織 agent、skill 與指令，repo 描述提到有驗證與 eval（未實測）。
- **davila7/claude-code-templates**：目錄中也收 agent，另有 CLI 安裝 hooks、MCP 等其他元件。

## 🛠️ 項目支援

- **安裝方式**：
  - clone repo 後執行 `scripts/install.sh`，只需要 shell；也可直接複製 `.md` 到 `~/.claude/agents/`。
  - 桌面 App 從另一個 repo（msitarzewski/agency-agents-app）下載，macOS 可用 Homebrew 安裝。
- **文檔品質**：README 詳細，涵蓋各部門角色清單、各工具的安裝說明、使用案例與設計理念；個別 agent 檔的深度不一。
- **社群活躍度**：
  - 上百名貢獻者，最近一個月內持續合併 PR。
  - open issue 數量多；有 GitHub Discussions。
  - 社群維護多種語言的翻譯分支，包含簡體中文、日文、韓文等，沒有正體中文版。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 角色與工具支援都廣；缺效果評測與自動選角 |
| 易用性 | 4 | 安裝腳本與桌面 App 降低門檻；要自己挑角色 |
| 文檔品質 | 4 | README 完整；個別 agent 品質不一 |
| 社群活躍度 | 5 | 貢獻者多，持續合併 PR，有多語言翻譯 |
| 長期前景 | 3 | 角色持續增加，但數量擴張快於品質把關 |

- **推薦指數**：可參考。結構化的寫法與多工具安裝很有參考價值，但角色品質不一，也沒有證據顯示能提升產出；適合挑幾個角色改寫後使用，不適合整包導入。
- **適合對象**：已經在用 AI 編碼工具、想要現成角色當起點，或想學習怎麼寫 agent 提示詞的開發者與團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/msitarzewski/agency-agents)
- [README](https://github.com/msitarzewski/agency-agents#readme)
- [Frontend Developer agent](https://github.com/msitarzewski/agency-agents/blob/main/engineering/engineering-frontend-developer.md)
- [Evidence Collector agent](https://github.com/msitarzewski/agency-agents/blob/main/testing/testing-evidence-collector.md)
- [NEXUS Quick-Start Guide](https://github.com/msitarzewski/agency-agents/blob/main/strategy/QUICKSTART.md)
- [Hermes 路由 plugin 說明](https://github.com/msitarzewski/agency-agents/blob/main/integrations/hermes/README.md)
- [桌面 App repo](https://github.com/msitarzewski/agency-agents-app)
- [桌面 App 網站](https://agencyagents.app)
