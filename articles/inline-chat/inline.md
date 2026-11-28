---
title: Inline
summary: 以 thread 為核心、可接 AI agent 的工作聊天 App，原生客戶端與伺服器以 AGPL-3.0 開源
discovered: 2026-09-26
repo: inline-chat/inline
homepage: https://inline.chat
tags: [swift, typescript, api, ai, beta]
rating: 觀望
source: 其他
---
# Inline

## 📌 項目簡介

Inline 是以 thread 為核心的工作聊天 App，想取代 Slack、Discord、Telegram 在團隊協作上的角色，也把 AI agent 當成聊天裡的成員。目前只有 macOS 與 iOS 的 beta 版。這個 repo 放的是整個產品的程式碼：Swift 寫的 iOS、macOS 原生 App，Bun／TypeScript 寫的伺服器，以及 SDK、CLI、MCP 與各種 agent 整合。核心以 AGPL-3.0-only 開源，SDK、CLI 等開發者元件用 Apache-2.0。不過伺服器目前不支援自架，使用者實際上用的是官方託管的服務。

## ✨ 主要功能

- **核心特色**：
  - Thread 是基本單位，可以從即時來回延續成跨日的非同步討論。
  - README 的設計說明（原始碼中，頁面上沒有顯示）提到：thread 有編號、可用連結分享；側邊欄只放當下要看的對話；Spaces 以分頁開關不同團隊與社群。
  - AI agent 整合：可在 thread 裡使用自己電腦上的 Codex、Claude Code、OpenCode、Amp，或 Hermes Agent、OpenClaw。官方標示 Codex 為穩定，Claude Code、OpenCode、Hermes 為 beta，Amp、OpenClaw 為實驗性。每個 thread 有各自的 agent session。
  - 另有 ChatGPT plugin 與 MCP，讓 LLM 讀取對話、發訊息。
- **技術亮點**：
  - iOS 與 macOS 是原生 Swift App，本機資料庫用 SQLCipher 加密。
  - 協定以 Protocol Buffers 定義（`proto/core.proto`），TypeScript 與 Rust 都有對應套件。
  - 開發者介面：HTTP 的 Bot API（polling 或 webhook）、WebSocket 的 Realtime API；套件有 `@inline-chat/realtime-sdk`、`@inline-chat/bot-client`，以及實驗性的 Rust crate `inline-sdk`、`inline-client`。
  - CLI 用 Rust 寫，可搜尋、發訊息、寫自動化腳本，也負責在本機架設 agent bridge。
- **使用方式**：一般使用者從官網下載 macOS beta，或加入 iOS TestFlight。開發者從官方文件挑 CLI、Bot API 或 Realtime API 開始。

## 🎯 使用場景

- **適用情況**：
  - 團隊覺得 Slack 頻道太吵，想改用以 thread 為主的溝通方式。
  - 想在聊天裡直接叫本機的 coding agent 做事，或讓 LLM 透過 MCP 讀寫團隊對話。
  - 想為 Inline 寫 bot，或把內部系統的通知接進來。
- **目標用戶**：全員使用 Mac 與 iPhone 的小團隊；研究「聊天加 AI agent」工作流程的開發者；關注新一代工作聊天產品的人。
- **實際應用**：在 thread 中收集回饋、追 bug、寫規格；用 Bot API 接 CI 通知；在 thread 裡請 Codex 處理程式碼工作（未實測）。

## ⚖️ 優劣分析

**優點**

- 產品理念清楚：以 thread 為單位，介面上只留當下需要的對話。
- 原生 App，和 Electron 系的聊天工具形成差異。
- AI agent 整合是主要賣點，CLI、MCP、bot、多種 agent 都有官方支援，同類產品少見。
- 程式碼公開：客戶端與伺服器在 AGPL-3.0 下可以審視；SDK、CLI、外掛採 Apache-2.0，整合限制低。
- 開發非常活躍，幾乎每天都有 commit，CLI 與 SDK 頻繁發版。

**限制**

- 平台只有 macOS 與 iOS，且都是 beta；Web 在規劃中，Android、Windows、Linux 尚未開始。
- 不支援端對端加密；官方安全頁寫 E2EE 在路線圖上，至少會先做私訊，沒有時程。
- 原始碼公開但不能實際自架：伺服器 README 寫明「不是受支援的自架指南」，安全頁說自架選項還在規劃。
- 授權曾經變動：LICENSE 在 2026 年 6 月一度改為專有授權，2026 年 9 月整併 repo 時改回 AGPL-3.0。之後會不會再變，無法從現有資料判斷。
- 不接受外部 Pull Request，連文件修改也不收；實際開發集中在兩位主要維護者。
- CLI 的官方版本預設把指令與錯誤的中繼資料回報給 Sentry，可設 `INLINE_CLI_TELEMETRY=off` 關閉。
- 官網與文件沒有寫收費方式（不確定）。

**替代方案**

- **Slack**：市場主流、跨平台完整，但頻道噪音正是 Inline 想解決的問題。
- **Zulip**：同樣以 topic 串接對話，完全開源且可自架（未實測）。
- **Mattermost、Rocket.Chat**：開源、可自架，適合有合規或私有部署需求的團隊（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - App：官網下載 macOS 版，iOS 走 TestFlight。
  - CLI：Homebrew cask 或官方安裝腳本，支援 Apple silicon 的 macOS 與 Linux。
  - SDK：npm 上的 `@inline-chat/*` 套件，以及 Rust crate。
  - 伺服器：需要 Bun 與 PostgreSQL，只提供開發用的啟動說明。
- **文檔品質**：官方文件站涵蓋 CLI、agent 設定、MCP、Bot API、Realtime API、Rust SDK 與安全說明，結構清楚。`LICENSING.md` 逐一列出哪些路徑屬於 Apache-2.0。
- **社群活躍度**：
  - 幾乎所有 commit 來自兩位主要維護者，commit 頻率很高；README 未寫團隊規模。
  - 不收外部程式碼，社群參與以回報問題、在 App 內的 Town Hall 社群交流、自行開發整合為主。
- **授權條款**：
  - 核心（App、伺服器等未特別列出的部分）為 AGPL-3.0-only。
  - SDK、MCP、bot client、protocol、CLI、Rust crates、外掛與 `skills/inline/` 為 Apache-2.0。
  - 第三方元件依各自授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 3 | thread 與 agent 整合有特色；只有 Apple 平台，還在 beta |
| 易用性 | 3 | Apple 使用者上手容易；其他平台無法使用 |
| 文檔品質 | 4 | 開發者文件完整，授權邊界寫得清楚 |
| 社群活躍度 | 3 | 開發很活躍，但團隊小、不收外部貢獻 |
| 長期前景 | 2 | 產品早期、團隊小，授權曾變動，自架與 E2EE 都還沒有時程 |

- **推薦指數**：觀望。產品理念與 AI agent 整合值得關注，程式碼也以 AGPL-3.0 公開；但只有 Apple 平台的 beta、不能自架、不支援 E2EE，授權也變動過，現階段不適合當團隊的主力溝通工具。
- **適合對象**：全員用 Mac 與 iPhone、想嘗試在聊天裡用 AI agent 的小團隊或開發者。需要跨平台、自架、端對端加密或合規稽核的組織，應改看 Zulip 或 Mattermost。

## 🔗 參考來源

- [GitHub repo](https://github.com/inline-chat/inline)
- [README](https://github.com/inline-chat/inline#readme)
- [官方網站](https://inline.chat)
- [官方文件](https://inline.chat/docs)
- [Agent 設定](https://inline.chat/docs/agents)
- [開發者文件](https://inline.chat/docs/developers)
- [安全說明](https://inline.chat/docs/security)
- [LICENSING.md](https://github.com/inline-chat/inline/blob/main/LICENSING.md)
- [CONTRIBUTING.md](https://github.com/inline-chat/inline/blob/main/CONTRIBUTING.md)
- [伺服器 README](https://github.com/inline-chat/inline/blob/main/server/README.md)
- [CLI README](https://github.com/inline-chat/inline/blob/main/cli/README.md)
- [改回 AGPL-3.0 的 commit](https://github.com/inline-chat/inline/commit/08e434a699344d591683dd73410e35bafc853171)
