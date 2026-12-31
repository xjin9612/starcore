---
title: OpenUI
summary: 讓 LLM 用精簡 DSL 串流產生 UI 的生成式介面框架，跨網頁、行動與聊天平台
discovered: 2026-12-12
repo: thesysdev/openui
homepage: https://www.openui.com
tags: [typescript, framework, ui-components, ai, frontend]
rating: 推薦
source: 社群
---
# OpenUI

## 📌 項目簡介

OpenUI 是 Thesys 開源的生成式 UI（Generative UI）框架。它要解決的問題是：LLM 只回文字或 markdown，想讓它回圖表、表單、表格時，常見做法是叫模型輸出 JSON 樹，既耗 token 又難以邊收邊畫。OpenUI 的核心是 OpenUI Lang，一種一行一個敘述的精簡語言。你先定義允許的元件庫，由元件庫產生 system prompt；模型照這份 prompt 輸出 OpenUI Lang，renderer 邊串流邊渲染。同一份輸出可以畫在 React、Vue、Svelte、Angular、SwiftUI、Jetpack Compose，也能轉成 Slack、Teams、Discord、Telegram、WhatsApp 的原生互動訊息。repo 同時包含語言規格、各平台函式庫與 Thesys 雲端服務的入口。

## ✨ 主要功能

- **核心特色**：
  - OpenUI Lang：每行把一個名稱綁到一個值，名稱可以先用後定義。第一行給出頁面骨架，後面的行逐步填入內容，所以任何半截程式都能渲染。
  - 規格文件放在 `spec/`：`overview.md`（1.0）、`language.md`（1.1，用 RFC 2119 的 MUST／SHOULD 寫成）、`prompt.md`，另附 conformance fixtures，讓其他語言的實作能對照測試。
  - 元件庫驅動 prompt：用 Zod schema 定義元件的 props，`generateSystemPrompt` 依元件庫產生指示，模型只能輸出你註冊過的元件。
  - 容錯：規格要求出錯時只移除最小的壞掉片段，其他部分照常渲染。
  - 客戶端互動：`$name` 狀態、`@Sum`、`@Filter` 等內建函式、`Query`／`Mutation` 與 `@Set`、`@ToAssistant` 等 action 都在客戶端執行，不必再問模型。
  - 現成元件與介面：React 端有內建元件庫（圖表、表單、表格、版面）與聊天介面；另有 dashboard 元件庫、React Email 元件、瀏覽器 script bundle。
- **技術亮點**：
  - `@openuidev/lang-core` 不依賴任何 UI 框架，負責解析、產生 prompt 與執行期求值；各平台 renderer 建在它上面。
  - `@openuidev/channels` 把同一份輸出編譯成 Slack Block Kit、Teams Adaptive Cards、Discord Components V2 等格式，使用者點擊後訊息原地更新。
  - 整合面廣：LangChain／LangGraph（透過 AG-UI）、Vercel AI SDK、assistant-ui，以及 Google 的 A2UI 協定。
  - Python 端有 `openui-server`（PyPI），和 `@openuidev/server` 同版號發布。
- **使用方式**：執行 `npx @openuidev/cli@latest create --name genui-chat-app` 產生一個可運作的聊天 app。已有專案則安裝 `@openuidev/react-lang` 與 `@openuidev/react-ui`，伺服器端送 system prompt，客戶端用 `Renderer` 渲染模型的串流文字。

## 🎯 使用場景

- **適用情況**：
  - AI 助理或 copilot 的回答需要圖表、表格、表單，而不是一大段 markdown。
  - 同一個 agent 要同時服務網頁、手機 app 與 Slack／Teams 等聊天平台。
  - 想限制模型只能用自家設計系統的元件，不讓它自由產生 HTML。
- **目標用戶**：開發 AI 產品前端的工程師、做 agent 介面的團隊、需要在聊天平台呈現互動卡片的 bot 開發者。
- **實際應用**：`ADOPTERS.md` 列出十多個自填的使用者，例如 Productboard、可觀測性平台 Oodle 用它渲染 metrics 與 incident 調查畫面、個人助理 GAIA 在對話中嵌入互動卡片。這份清單由使用者自行加入，維護者不做驗證。

## ⚖️ 優劣分析

**優點**

- 核心以 MIT 授權開源，可以自帶模型：`openui-self-hosted` 範本只需要 `OPENAI_API_KEY`，設定 `OPENAI_BASE_URL` 就能接任何 OpenAI 相容服務。
- 一份 DSL 對應六種 UI 框架與五個聊天平台，覆蓋面在同類專案中最廣。
- 規格寫成可實作的文件並附 conformance fixtures，不只是「看程式碼才知道」的格式。
- token 精簡有實際效益：輸出越短，首屏與完整渲染越快，成本也越低。
- 開發節奏快：changesets 管理版本，最近一週幾乎每天都有 npm 套件發布。

**限制**

- 「The Open Standard for Generative UI」由 Thesys 提出，規格也由 Thesys 撰寫與維護，目前沒有標準組織參與。
- 「最多少 67% token」是最佳情況。`benchmarks/` 的七個情境合計約少 47%（對 YAML）到 53%（對 Vercel JSON-Render）。比較對象包含 Thesys 自家的 C1 JSON。
- benchmark 的測法要注意：模型（GPT-5.2，temperature 0）只產生 OpenUI Lang，其他格式是把同一份 AST 轉換出來的。它量的是格式本身的長度，不是模型直接輸出 JSON 時的實際表現，也沒有比較輸出正確率。
- README 的比較表（token 1x 對 3x、延遲 4.9 秒對 14.2 秒）是廠商自評，沒有第三方驗證。
- 部分功能綁 Thesys 雲端：CLI 互動模式的預設範本是 `openui-cloud`，需要 `THESYS_API_KEY`；`@openuidev/server` 的 Autofix 與 OpenUI Gateway、`@openuidev/observability-cloud` 也走 Thesys 服務。
- 套件成熟度不一：React、Vue、Svelte 等 renderer 已到 1.x，但 `@openuidev/server` 是 0.9、`intelligent-ui-library` 是 0.0.6，API 可能還會變動。
- 套件數量多（二十個左右），初次接觸要先弄清楚該裝哪幾個。
- 模型要先學會一種新語言。輸出品質仍取決於模型遵守 system prompt 的程度；repo 為此提供 Autofix，但那是雲端服務。

**替代方案**

- **json-render（Vercel）**：JSON Patch 串流，支援網頁、行動、PDF、email、影片等輸出。
- **A2UI（Google）**：Google 提出的 agent UI 協定；OpenUI 也提供 `@openuidev/a2ui` 套件，用 OpenUI Lang 當 A2UI 的元件內容。
- **CopilotKit**：偏重 React copilot 介面與 agent 整合。
- **Vercel AI SDK 的 tool 渲染**：用 tool call 回傳結構化資料再對應到元件，不需要新語言，但每種 UI 都要自己接（未實測比較）。

## 🛠️ 項目支援

- **安裝方式**：
  - 新專案：`npx @openuidev/cli@latest create`，可選 cloud 或 self-hosted 範本，後端可選 LangGraph、Vercel AI SDK、Vercel Eve。
  - 既有專案：npm 安裝對應框架的 `@openuidev/*-lang` 套件；SwiftUI 用 Swift Package Manager，Jetpack Compose 用 Gradle plugin `com.openui`；Python 用 `pip install openui-server`。
  - 給 AI coding agent：`npx skills add thesysdev/skills --skill openui` 安裝官方 Agent Skill。
- **文檔品質**：openui.com 有完整文件、Playground 與 cookbooks；`examples/` 依 agent 框架、app 框架、設計系統分類提供參考實作。規格文件寫得嚴謹，對要自行實作 renderer 的人很有用。
- **社群活躍度**：
  - 2026-12-12 的數字：22,955 stars、1,760 forks、249 個 open issues。
  - 65 位貢獻者（含 bot 與匿名提交者）。前十名中多數是 Thesys 員工帳號，另有 Devin 與發版 bot；外部貢獻占比低。
  - 最近一次 push 在 2026-12-11。GitHub Release 以單一套件為單位發布，最新一筆是 `@openuidev/dashboard-library@1.2.0`（2026-12-11）。
  - CONTRIBUTING 要求先開 issue、等維護者同意再送 PR。有 Discord 社群。
- **授權條款**：MIT，著作權人是 Thesys Inc.。雲端服務（Gateway、Autofix、觀測）的使用條款另計，本文沒有查證。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 規格、六種 renderer、五個聊天平台、元件庫、CLI 與伺服器工具都齊 |
| 易用性 | 4 | CLI 一行起步；套件多、要學新語言，自架與雲端的界線要自己分清 |
| 文檔品質 | 5 | 官網文件、Playground、cookbooks 與可實作的規格加 fixtures |
| 社群活躍度 | 4 | stars 與發版頻率很高；貢獻集中在 Thesys 團隊 |
| 長期前景 | 4 | 投入大、採用者增加中；方向由單一公司主導，標準地位未定 |

- **推薦程度**：推薦。要讓 LLM 回應可互動的 UI，它是目前覆蓋平台最廣、規格最完整的開源選項之一，核心也能完全自架。但「開放標準」由 Thesys 提出，目前沒有標準組織參與，benchmark 由自家設計，部分進階功能綁 Thesys 雲端，所以不列為必備。
- **適合對象**：要在 AI 產品裡呈現圖表、表單等結構化回答的前端團隊，以及要讓同一個 agent 同時出現在網頁、手機與聊天平台的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/thesysdev/openui)
- [README](https://github.com/thesysdev/openui#readme)
- [官方網站與文件](https://www.openui.com)
- [規格 overview.md](https://github.com/thesysdev/openui/blob/main/spec/overview.md)
- [規格 language.md](https://github.com/thesysdev/openui/blob/main/spec/language.md)
- [Benchmarks 方法說明](https://github.com/thesysdev/openui/tree/main/benchmarks)
- [CLI 範本說明](https://github.com/thesysdev/openui/tree/main/templates)
- [ADOPTERS.md](https://github.com/thesysdev/openui/blob/main/ADOPTERS.md)
- [CONTRIBUTING.md](https://github.com/thesysdev/openui/blob/main/CONTRIBUTING.md)
- [@openuidev/server README](https://github.com/thesysdev/openui/tree/main/packages/server)
