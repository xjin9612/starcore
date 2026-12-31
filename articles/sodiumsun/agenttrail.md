---
title: agenttrail
summary: 本機執行的 AI coding agent 觀測工具，把專案畫成即時地圖，對照 agent 宣稱的計畫與實際改動的檔案
discovered: 2026-08-31
repo: sodiumsun/agenttrail
tags: [nodejs, dev-tools, ai, experimental]
rating: 觀望
source: 其他
---
# agenttrail

## 📌 項目簡介

agenttrail 是本機執行的 AI coding agent 觀測工具。在專案目錄執行 `npx agenttrail`，瀏覽器會開一個看板，把專案畫成元件地圖，顯示 Claude Code、Codex 等 agent 正在改哪一塊、回報了哪些任務、現在在做什麼。它要解決的問題是：agent 跑了半小時，你不知道它在推進、卡住，還是把已完成的部分又翻掉重做，只能回頭讀多個終端機的紀錄。核心做法是對照兩種訊號：`PLAN.md` 裡宣告的意圖，以及檔案系統上實際發生的寫入。它只讀不寫，不執行 agent、不指派工作，也不判定任務完成。

## ✨ 主要功能

- **核心特色**：
  - 元件地圖：卡片顯示進度、done／working／blocked 狀態、相依箭頭與虛線關聯。
  - Run card：從 agent 的本機紀錄讀出 session、工具呼叫、檔案軌跡、子 agent 與任務清單。
  - 已完成的元件在對應檔案再次被改動時會亮起，用來抓出返工。
  - 即時檔案樹、多個 repo 的總覽；沒有 `PLAN.md` 時改從 git 的分支與 worktree 推出地圖。
  - 另有 Herdr 桌面 app 的 mod，在 agent 旁的側欄顯示同一張地圖。
- **技術亮點**：
  - Claude Code 與 Codex 直接讀 `~/.claude/projects`、`~/.codex/sessions` 的本機紀錄，不需安裝任何東西；Claude Code hooks 是選配，用來讓事件即時送達。
  - pi 有專用擴充；其他 agent 可透過 ingest API 自行回報事件。
  - daemon 是零相依的 Node 程式加一個靜態頁面，只綁 `127.0.0.1`，沒有帳號、telemetry、模型呼叫與雲端服務。
  - `PLAN.md` 是人看得懂的 Markdown 約定：`{#id}` 穩定識別元件、`files:` 對應檔案、`[~]`／`[x]`／`[!]` 標示狀態、`needs:` 畫相依。
- **使用方式**：先執行 `npx agenttrail` 看檔案活動與 run card。要完整地圖時執行 `npx agenttrail init`，再把看板上的 backfill prompt 貼給 agent，讓它讀程式碼與 git 歷史補出元件地圖。

## 🎯 使用場景

- **適用情況**：
  - 長時間放手讓 agent 自主工作，需要判斷該不該插手。
  - 同時有多個 session 或多個 repo 在跑 agent。
  - 想用一份純文字計畫當 agent 之間的交接上下文。
- **目標用戶**：重度使用 Claude Code、Codex 的個人開發者，尤其是同時開多個 session 的人。
- **實際應用**：離開座位前啟動 agent，回來看地圖判斷進度；看到已完成元件又被改動，回頭確認是否退步。

它不處理 token 用量、延遲、成本這類 LLM 觀測，也不提供團隊共用或跨機器彙整的儀表板。

## ⚖️ 優劣分析

**優點**

- 導入成本低：一行 `npx`、零相依，單純觀看不會改動 repo。
- 安全邊界清楚：只綁本機、唯讀開啟 agent 紀錄、不介入 agent 行為。
- 「宣告對照實際」的切入點，比重播 transcript 更快得到判斷。
- `PLAN.md` 是純文字，不用這個工具也能留著當計畫文件。

**限制**

- 單人專案：所有提交都來自作者一人；GitHub Release 只有 Kitchen 的 alpha 版，主程式只發布到 npm。
- 版本還在 0.x，介面與 `PLAN.md` 約定可能變動；先前的實驗性 3D 檢視 Kitchen 已停止維護。
- 支援深度不一：Claude Code 最完整；Codex 新版很少寫入計畫，任務清單多半顯示為未知；Cursor 沒有 session adapter，只看得到檔案變動。
- 依賴各 agent 的本機紀錄格式，agent 改版時可能失效；雲端 session 看不到。
- 完整價值取決於 agent 持續、誠實地維護 `PLAN.md`；FAQ 也提醒「任務完成」只代表 agent 這樣回報。
- 執行 `init` 會改寫 `CLAUDE.md`、`AGENTS.md` 並可安裝 hooks，非互動模式預設全部同意。
- Run card 會顯示縮短的指令與搜尋字串，錄影分享前要先檢查。
- README 寫明 Windows 尚未測試，自動測試只跑 Linux 與 macOS。

**替代方案**

- **Claude Code 內建的 todo 與 transcript**：資訊就在終端機裡，但缺乏跨元件的全局視角。
- **Langfuse、LangSmith 等 LLM observability**：面向 trace、token 與成本，關注層次不同（未實測）。
- **`git status` 加自建監看腳本**：最輕量，但沒有計畫與實際的對照。

## 🛠️ 項目支援

- **安裝方式**：需要 Node.js 20 以上，執行 `npx agenttrail`，不需全域安裝。`npx agenttrail up` 可在重開機後恢復看板，`npx agenttrail autostart` 設定登入時啟動。
- **文檔品質**：README 清楚且坦白限制，附 FAQ、`PLAN.md` 範例與 demo GIF；`docs/` 另有觀測原理與 ingest API 說明。缺完整的 CLI 參數說明。
- **社群活躍度**：
  - 作者單人維護，最近一次提交在 2026 年 11 月初。
  - 已有外部使用者開 issue 與 PR，例如 Windows 測試與 pi 支援。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 3 | Claude Code 支援完整，其他 agent 只有部分資訊 |
| 易用性 | 4 | `npx` 一行即用；完整地圖要 `init` 並讓 agent 維護 `PLAN.md` |
| 文檔品質 | 4 | README 與 FAQ 清楚坦白，CLI 參數說明不足 |
| 社群活躍度 | 2 | 單人專案，社群剛起步 |
| 長期前景 | 2 | 概念有新意，但依賴各 agent 的紀錄格式，目前由一人維護 |

- **推薦程度**：觀望。「宣告對照實際」的觀測角度有新意，試用成本也低；但仍是 0.x 的單人專案，依賴外部紀錄格式，不建議把團隊流程綁在它的約定上。
- **適合對象**：每天讓 Claude Code 長時間自主工作、被「不知道它跑到哪了」困擾過，願意試用早期工具的個人開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/sodiumsun/agenttrail)
- [README](https://github.com/sodiumsun/agenttrail#readme)
- [npm 套件](https://www.npmjs.com/package/agenttrail)
- [觀測原理與本機資料（docs/OBSERVABILITY.md）](https://github.com/sodiumsun/agenttrail/blob/main/docs/OBSERVABILITY.md)
- [Ingest API（docs/INGEST.md）](https://github.com/sodiumsun/agenttrail/blob/main/docs/INGEST.md)
