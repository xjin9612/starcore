---
title: Penpot
summary: 開源的介面設計與原型平台，基於 SVG、CSS 等開放標準，有設計 token、元件與即時協作，可自架
discovered: 2026-04-04
repo: penpot/penpot
homepage: https://penpot.app
tags: [multi-lang, design, self-hosted, stable, production]
rating: 推薦
source: 其他
---
# Penpot

## 📌 項目簡介

Penpot 是開源的介面設計與原型平台，常被拿來當 Figma 的開源替代品。它在瀏覽器中執行，可以用官方的雲端版，也可以部署在自己的伺服器上。設計以 SVG、CSS、HTML、JSON 等開放標準表達，Flex 與 Grid 版面的行為和實際的 CSS 一致，開發者能直接取用程式碼。專案由西班牙公司 Kaleidos 開發，另有付費的 Enterprise 方案。

## ✨ 主要功能

- **核心特色**：
  - 向量設計、原型與互動流程，多人即時協作，也可以單人使用。
  - 設計系統：元件、變體（variants）與原生的設計 token，token 可跨檔案與共用資料庫同步。
  - CSS Flex 與 Grid 版面，用來做響應式介面。
  - Inspect 模式：直接取得 SVG、CSS 與 HTML 程式碼。
  - 外掛系統、webhook 與以 access token 存取的 API。
  - MCP server：讓 AI 工具讀取與操作設計檔。
- **技術亮點**：
  - 主程式用 Clojure（後端，跑在 JVM）與 ClojureScript（前端）寫成，資料庫是 PostgreSQL。
  - 新的渲染引擎用 Rust 編成 WebAssembly、以 Skia 透過 WebGL 繪製；2.16 起是使用者可開啟的 beta 選項，後續版本持續擴大使用範圍。
- **使用方式**：在雲端版註冊或自架後，建立專案與檔案，邀請團隊成員一起編輯，開發者用 Inspect 模式取得樣式與程式碼。

## 🎯 使用場景

- **適用情況**：
  - 團隊需要協作式的介面設計工具，又不想把設計檔放在第三方 SaaS。
  - 組織有法規或資安要求，設計工具必須部署在內部網路。
  - 想用設計 token 讓設計與程式碼共用同一份樣式定義。
- **目標用戶**：UI／UX 設計師、前端開發者、開源專案、需要私有部署的企業。
- **實際應用**：在內部伺服器自架 Penpot，設計師維護元件庫與 token，前端工程師從 Inspect 模式取得 CSS。

## ⚖️ 優劣分析

**優點**

- 開源且可自架，雲端版的免費方案也包含完整的設計功能。
- 基於開放標準，設計檔不鎖在專有格式裡。
- 對開發者友善：Flex／Grid 版面、設計 token、Inspect 與 API 都貼近實際程式碼。
- 開發活躍，2.x 版持續加入設計 token、變體、外掛與 MCP 等功能。

**限制**

- 功能廣度與外掛生態仍不及 Figma（作者的評價）。
- 大型檔案的效能常被提出；官方的 WebGL 新渲染引擎仍在 beta，實際改善幅度未實測。
- 自架元件多：官方 compose 包含前端、後端、匯出服務、Admin Console、MCP、PostgreSQL 與 Valkey；2.19 起 Admin Console 是必要服務，升級前要讀 release notes。
- 部分版本升級有資料遷移：例如 2.19.0 的大型實例要先依官方 runbook 手動遷移資料。
- 集中管理、權限與 SSO 等治理功能放在付費的 Enterprise 方案。

**替代方案**

- **Figma**：業界主流，功能與外掛生態最完整；閉源 SaaS，不能自架。
- **Sketch**：macOS 原生的設計工具，閉源付費（未實測）。
- **Adobe XD**：Adobe 已停止積極開發，不建議新專案採用。

## 🛠️ 項目支援

- **安裝方式**：
  - 雲端版：直接在 design.penpot.app 註冊使用。
  - 自架：官方提供 Docker 與 Kubernetes 的安裝方式，也能透過 Elestio 等平台部署。
- **文檔品質**：官方有使用者指南、技術指南（自架、設定、架構）、貢獻指南、學習中心與 YouTube 教學，內容完整。
- **社群活躍度**：
  - 數百名貢獻者，最近一個月內有多個修正版發布。
  - 有官方社群論壇與大使計畫，回報問題可用 GitHub Issues 或 Taiga。
- **授權條款**：MPL-2.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 設計、原型、元件、token 都有；廣度與外掛生態不及 Figma |
| 易用性 | 4 | 雲端版即開即用；自架元件多、升級要留意遷移 |
| 文檔品質 | 4 | 使用者與技術文件完整，有教學影片 |
| 社群活躍度 | 4 | 公司全職開發，發版頻繁 |
| 長期前景 | 4 | 有付費方案支撐，持續推出新功能與新渲染引擎 |

- **推薦指數**：推薦。需要開源、可自架的介面設計工具時，Penpot 是最成熟的選擇，適合多數團隊；重度依賴 Figma 外掛或處理超大型檔案時，要先試用評估。
- **適合對象**：需要免費或私有部署設計工具的設計與開發團隊，以及重視開放格式的開源專案。

## 🔗 參考來源

- [GitHub repo](https://github.com/penpot/penpot)
- [README](https://github.com/penpot/penpot#readme)
- [官方網站](https://penpot.app)
- [價格方案](https://penpot.app/pricing)
- [技術指南（自架）](https://help.penpot.app/technical-guide/getting-started/)
- [2.19.0 release notes](https://github.com/penpot/penpot/releases/tag/2.19.0)
- [2.16.0 release notes（WebGL 渲染 beta）](https://github.com/penpot/penpot/releases/tag/2.16.0)
