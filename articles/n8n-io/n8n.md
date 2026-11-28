---
title: n8n
summary: 視覺化流程自動化與 AI 代理平台，可自架；授權是 fair-code，不是 OSI 開源授權
discovered: 2026-11-28
repo: n8n-io/n8n
homepage: https://n8n.io
tags: [typescript, automation, ai, self-hosted, stable]
rating: 推薦
source: 社群
---
# n8n

## 📌 項目簡介

n8n 是流程自動化平台，在視覺化畫布上把觸發器、各種服務的節點與程式碼串成工作流程，也能建立 AI 代理。它可以用官方雲端，也可以自架。授權是 n8n 自訂的 Sustainable Use License，官方稱為 fair-code：原始碼公開、可自架，但限制商業用途，不是 OSI 認可的開源授權。專案由德國公司 n8n GmbH 開發，付費方案提供 SSO、Git 版本控制等企業功能。

## ✨ 主要功能

- **核心特色**：
  - 視覺化工作流程編輯器，支援分支、迴圈、錯誤處理與人工審核步驟。
  - 大量內建整合節點；README 寫 1500+，repo 描述寫 400+，兩者的計算方式不確定。
  - Code 節點可寫 JavaScript 或 Python，也能呼叫 HTTP API 接沒有現成節點的服務。
  - AI 節點：串接 OpenAI、Anthropic、Google 與開源模型，建立有工具呼叫的多步驟代理；可當 MCP client 與 MCP server。
  - 官方範本庫有數千個現成工作流程。
- **技術亮點**：
  - 以 TypeScript 撰寫，後端跑在 Node.js（要求 24 以上），前端是 Vue。
  - 資料庫只支援 SQLite（預設）與 PostgreSQL。
  - Queue mode 以 Redis 分派執行給多個 worker，用來水平擴充。
- **使用方式**：用 Docker 啟動後，在 `localhost:5678` 的編輯器拖拉節點建立流程，設定憑證後啟用；之後由排程、webhook 或其他觸發器自動執行。

## 🎯 使用場景

- **適用情況**：
  - 串接多個 SaaS 或內部系統，取代手寫的膠水腳本。
  - 需要把自動化流程與資料留在自己的伺服器上。
  - 想用 LLM 建立能呼叫內部工具的 AI 代理，又需要流程控制與執行紀錄。
- **目標用戶**：開發者、DevOps 與 IT 人員、技術型營運人員、需要私有部署的企業。
- **實際應用**：表單送出後寫入資料庫並通知聊天群組；定時抓取資料、交給 LLM 摘要後寄出報告；webhook 收到告警後自動開工單。

## ⚖️ 優劣分析

**優點**

- 自架的社群版免費，官方文件說它包含「幾乎完整的功能」；官方文件與價格頁都沒有寫社群版的執行次數上限，實際上限取決於自己的硬體。
- 視覺化與程式碼並用，複雜邏輯可直接寫 JavaScript 或 Python。
- 整合節點、範本與社群內容豐富，AI 代理功能持續擴充。
- 發版非常頻繁：2.x 穩定版幾乎每天有修正版，1.x 也仍有維護版本。

**限制**

- 授權不是開源：Sustainable Use License 只允許內部業務、非商業或個人使用；散布只能免費且限非商業目的。把 n8n 當成付費服務提供給他人，需要另外取得授權。
- 檔名或目錄名含 `.ee` 的程式碼適用 n8n Enterprise License，正式環境使用要持有付費授權。
- 社群版沒有這些功能：自訂變數、環境、外部祕密管理、二進位資料外部儲存、log streaming、multi-main 模式、團隊專案、SSO（SAML、OIDC、LDAP）、工作流程與憑證的共用、Git 版本控制。
- 以 email 免費註冊社群版可解鎖資料夾、編輯器內除錯與自訂執行資料，其餘上述功能仍要付費的 Business 或 Enterprise。
- 自架 Business 與 Enterprise 授權會每天回報執行次數到 n8n 的授權伺服器。
- 雲端版依每月工作流程執行次數計價；價格頁列出 Starter 每月 20 歐元（年繳，2.5K 次）、Pro 每月 50 歐元（年繳，10K 次）。
- 自己維運要處理升級、備份與資料庫；高負載時要改用 PostgreSQL 與 queue mode。

**替代方案**

- **Zapier**：整合數量多的流程自動化 SaaS，不能自架（未實測）。
- **Make**：視覺化流程自動化 SaaS，不能自架（未實測）。
- **Node-RED**：以 flow 為基礎的低程式碼工具，Apache-2.0 授權，偏 IoT 與事件處理（未實測）。
- **Activepieces**：可自架的流程自動化平台，`ee` 目錄以外的程式碼是 MIT 授權，商業使用限制比 n8n 少（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Docker：`docker run -it --rm --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n`。
  - 安裝腳本：`curl -fsSL https://get.n8n.io | sh`，需要 Docker。
  - 官方雲端：註冊後有 14 天試用。
  - 自架 Business 方案只有自架版，價格頁列出每月 667 歐元（年繳，40K 次執行）；Enterprise 需洽業務。
- **文檔品質**：docs.n8n.io 涵蓋節點、自架、擴充、AI 與 API，另有範本庫與社群教學，內容完整。版本比較頁提醒各方案功能會變動，要以價格頁為準。
- **社群活躍度**：
  - 近千名貢獻者，最近一週內有多個穩定修正版。
  - 官方社群論壇活躍，有大量社群節點與教學。
- **授權條款**：
  - 主體：Sustainable Use License 1.0（fair-code，非 OSI 開源）。
  - `.ee` 檔案與目錄：n8n Enterprise License。
  - `master` 以外的分支內容不授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 整合、程式碼節點、AI 代理與擴充機制都很完整 |
| 易用性 | 4 | Docker 一行啟動、畫布直覺；進階流程與自架維運仍需技術背景 |
| 文檔品質 | 4 | 官方文件與範本豐富；各版本功能差異要另查價格頁 |
| 社群活躍度 | 5 | 發版極頻繁，貢獻者與社群內容多 |
| 長期前景 | 4 | 公司營運穩定、功能擴張快；授權限制商業轉售 |

- **推薦指數**：推薦。要自架流程自動化或 AI 代理時，n8n 是功能最完整的選擇之一，內部使用的社群版就夠多數團隊用。要把 n8n 包進自己的付費產品，或需要 SSO、Git 版本控制時，先確認授權與付費方案。
- **適合對象**：要在自己伺服器上串接系統、做內部自動化的開發與 IT 團隊，以及想用視覺化方式建立 AI 代理的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/n8n-io/n8n)
- [README](https://github.com/n8n-io/n8n#readme)
- [LICENSE.md（Sustainable Use License）](https://github.com/n8n-io/n8n/blob/master/LICENSE.md)
- [LICENSE_EE.md（Enterprise License）](https://github.com/n8n-io/n8n/blob/master/LICENSE_EE.md)
- [官方網站](https://n8n.io)
- [價格方案](https://n8n.io/pricing/)
- [官方文件](https://docs.n8n.io)
- [社群版與付費版功能比較](https://docs.n8n.io/deploy/host-n8n/community-edition-features/)
- [選擇雲端或自架](https://docs.n8n.io/choose-how-to-use-n8n/)
- [n8n@2.49.8 release](https://github.com/n8n-io/n8n/releases/tag/n8n%402.49.8)
- [Node-RED](https://github.com/node-red/node-red)
- [Activepieces](https://github.com/activepieces/activepieces)
