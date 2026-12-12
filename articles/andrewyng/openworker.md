---
title: OpenWorker
summary: 本機執行的 AI 同事桌面 App，附審批分級與沙箱，另有 Rust agent harness SDK
discovered: 2026-12-12
repo: andrewyng/openworker
homepage: https://openworker.com
tags: [python, framework, desktop, ai, beta]
rating: 推薦
source: 社群
---
# OpenWorker

## 📌 項目簡介

OpenWorker 是 andrewyng 帳號下的 AI agent 專案，同一個 repo 裡有三樣東西。主角是 OpenWorker Desktop App：在你的電腦上跑的「AI 同事」，能讀寫你授權的資料夾、執行終端指令、串接 Slack 與 Gmail 等工具，把請求做成簡報、整理好的資料夾或審過的 PR。第二樣是 harness SDK：Rust 寫的 agent 引擎，用 npm 套件 `@openworkerai/harness-sdk` 嵌進你自己的 App。第三樣是 WorkerBots：建在 SDK 上的終端 coding agent。它要解決的問題是：讓 agent 能動手做事，同時由人決定哪些動作要先經過同意。模型自備 key，也能用 Ollama 跑本機模型。

## ✨ 主要功能

- **核心特色**：
  - 工作資料夾授權：每個 session 只碰你指定的資料夾，寫檔前可要求先問你。
  - 連接器：連接器目錄列出 Slack、Gmail、Google Calendar、GitHub、HubSpot、Notion、Jira、Linear、瀏覽器自動化等，README 寫 25+ 個；也能透過 MCP 加工具。目錄中每個連接器的完成度沒有逐一確認。
  - 從 Slack 委派：在頻道 `@OpenWorker`，任務在你的桌機上跑，回覆回到原討論串。
  - 排程任務：晨報、週報等固定工作可排程，留下 transcript 供事後檢查。
  - 專職 coworker：針對特定工作預載工具與指示，第一批是資安類，能掃程式碼與相依套件、檢查雲端設定。
  - 模型：OpenAI、Anthropic、Google Gemini、OpenRouter 等雲端供應商，或 Ollama、LM Studio、llama.cpp、vLLM 本機模型。
- **技術亮點**：
  - 審批分四層。第一層是硬底線：危險、不可逆的操作永遠交給人，任何模式都降不下來。
  - 第二層是逐步放權：預設每個動作都要審批，單次同意可升級成常駐規則，再升級成設定檔白名單，每一步都可撤銷。
  - auto-approve 模式由一個審查模型放行例行動作，拿不準的交回給你；連續被拒會觸發斷路器，暫停審查模型。README 明說審查模型的判斷不是保證。
  - 第三層是稽核紀錄：每次工具呼叫都記錄放行來源（自動、人工或拒絕）與審查模型的理由。
  - 第四層是沙箱：指令與檔案工具可跑在 NVIDIA OpenShell 容器裡，容器只有 session 的資料夾與網路白名單，沒有 key。macOS 可改用系統內建沙箱，Windows 改用隱藏的本機帳號。
  - 無人值守的執行不會自我放行，待審項目停在收件匣等人回覆。
  - 架構：Tauri 加 React 的桌面外殼，監管本機 Python agent server；Python 引擎建在同帳號的 aisuite 上。SDK 則是另一套 Rust 引擎，TypeScript SDK 以子行程管理它，Rust 可直接嵌入。
- **使用方式**：下載 App，在 Settings → Models & Keys 接上模型，選一個工作資料夾，用自然語言交代任務。README 的第一個範例是：讀會議紀錄，整理成一頁 `brief.md`，寫檔前先問。

## 🎯 使用場景

- **適用情況**：
  - 想讓 agent 處理跨工具的日常工作，例如彙整 Slack、信件與行事曆，又不想把資料交給雲端 agent 服務。
  - 需要看得到 agent 做了什麼、能逐步放權的團隊。
  - 想在自己的桌面或 Web App 加入 agent 功能，但不想自己寫 agent loop、審批與 session 保存。
- **目標用戶**：重視本機執行與審批控制的知識工作者、需要資安掃描的工程師，以及要把 agent 嵌進產品的開發者。
- **實際應用**：
  - 每天早上排程產生晨報，彙整行事曆與未讀信件。
  - 在 Slack 討論串提及 OpenWorker，請它檢查某個 repo 的相依套件風險，修正提案在你核准前會再掃一次。
  - 用 harness SDK 搭一個只能整理特定資料夾的工具，移動檔案前先問使用者。

## ⚖️ 優劣分析

**優點**

- 審批設計是架構的一部分，不是外掛；硬底線、稽核紀錄與沙箱三者互補，README 也清楚說明審查模型的極限。
- 本機優先：agent loop、對話、連接器 token 與模型 key 都存在本機的 secret store。
- 不綁模型，雲端與本機模型都能用。
- 開發節奏快：從 2026-07 建立到 2026-12-12 已有十多個版本，最近一次提交就在當天。
- 同時給一般使用者（App）與開發者（SDK、WorkerBots）入口，SDK 附 coding agent 用的 builder skill。
- MIT 授權。

**限制**

- App 在 open beta，SDK 標明「Under active development」，API 還在變，暫不收 SDK 的 PR。
- Windows 版沒有程式碼簽章，SmartScreen 會警告；README 說簽章進行中。macOS 版有簽章與公證。
- 雲端元件不只 README 說的 OAuth broker。原始碼 `relay_client.py` 顯示，Slack 用「Add to Slack」模式時，事件經 OpenWorker Cloud 轉送到桌機；GitHub 的 `@ocw` 提及也走同一條 relay。手動填 token 的 Slack Socket Mode 不經雲端。
- App 會自動更新，並從 download.openworker.com 下載；更新來源在 GitHub Release 之外。
- 外部 PR 不一定被接受：README 說開發依內部清單進行，偏離方向或重複的功能 PR 可能不會合併。
- 桌面 App 用 Python 引擎，SDK 用 Rust 引擎，兩套引擎並存；長期是否統一不確定。
- WorkerBots README 寫「Once the release is published」才能從 npm 安裝，目前是否已上架不確定。

**替代方案**

- **Claude Cowork、ChatGPT agent 等商用 agent**：上手更快，但模型與資料流由廠商決定。
- **Open Interpreter**：同樣在本機執行指令，偏終端操作，預設逐一確認指令；審批分層較簡單（未實測）。
- **自己用 aisuite 搭**：README 建議想自寫 harness 的人從 aisuite 開始。
- **Claude Code、Codex CLI**：只做 coding 時，可取代 WorkerBots。

## 🛠️ 項目支援

- **安裝方式**：
  - App：從 README 的連結下載 macOS（Apple Silicon，macOS 12+）或 Windows 10/11 x64 安裝檔。
  - SDK：`npm install @openworkerai/harness-sdk`；或用 `npx @openworkerai/openworker-harness-builder` 把 builder skill 裝進專案。
  - 從原始碼：需要 Python 3.10+、Node 20+ 與 Rust toolchain，跑 `packaging/setup_dev_env.sh` 後分別啟動 Python server 與 UI。
  - 另有容器映像 `ghcr.io/andrewyng/openworker`，可整個跑在 OpenShell 沙箱裡。
- **文檔品質**：README 涵蓋 App 用法、審批設計、隱私與原始碼建置；`docs/` 有模型設定、本機模型、三平台沙箱、headless 等說明；SDK 有獨立 README、桌面與 Web 指南、線上文件。release notes 偏簡短。
- **社群活躍度**：
  - 2026-12-12 的數字：23,267 stars、3,434 forks、68 位貢獻者、229 個 open issue、268 個 open PR。
  - 開發集中在兩人：rohitprasad15（Rohit Prasad，也是 aisuite 提交最多的人）762 次提交，devikaverma 376 次；其餘貢獻者多在 15 次以下。
  - andrewyng 帳號名為 Andrew Ng，blog 指向 andrewng.org，同帳號有 aisuite，帳號屬於吳恩達的可信度高；但他在本 repo 只有 1 次提交。說「吳恩達親手打造」不準確，比較接近他帳號下由團隊開發的專案。
  - GitHub 最新 Release 是 v0.3.1（2026-10-05），tag 已到 v0.3.4；另有 builder skill 的預發布 skills-v0.1.0-beta.2（2026-11-07）。
- **授權條款**：MIT，版權人寫 Andrew Ng。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | App、SDK、終端工具與大量連接器都有；仍在 beta |
| 易用性 | 4 | App 下載即用；Windows 無簽章，連接器設定因模式而異 |
| 文檔品質 | 4 | README 與 docs 完整，審批與沙箱說明清楚；release notes 簡短 |
| 社群活躍度 | 4 | stars 與 issue 量大、每日提交；核心開發集中在兩人 |
| 長期前景 | 4 | 背後有 aisuite 團隊與知名帳號；兩套引擎與 API 仍在變動 |

- **推薦程度**：推薦。在開源的桌面 agent 裡，它的審批分層、稽核紀錄與沙箱是少見地完整，又不綁模型，值得一試。但它還在 open beta，Windows 無簽章，Slack 與 GitHub 的託管模式會經過雲端轉送，所以不列為必備。
- **適合對象**：想要一個本機執行、可控的 AI 同事的個人與小團隊，以及要把 agent 功能嵌進自家產品的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/andrewyng/openworker)
- [README](https://github.com/andrewyng/openworker#readme)
- [官方網站](https://openworker.com)
- [harness SDK README](https://github.com/andrewyng/openworker/blob/main/harness/README.md)
- [WorkerBots README](https://github.com/andrewyng/openworker/blob/main/workerbots/README.md)
- [OpenShell 沙箱說明](https://github.com/andrewyng/openworker/blob/main/docs/openshell.md)
- [Slack relay 原始碼](https://github.com/andrewyng/openworker/blob/main/coworker/connectors/relay_client.py)
- [Releases](https://github.com/andrewyng/openworker/releases)
- [Contributors](https://github.com/andrewyng/openworker/graphs/contributors)
- [aisuite](https://github.com/andrewyng/aisuite)
