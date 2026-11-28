---
title: Hoppscotch
summary: 開源的 API 開發與測試工具，有網頁版、桌面版與 CLI，可自架，定位是 Postman 的替代品
discovered: 2026-08-10
repo: hoppscotch/hoppscotch
homepage: https://hoppscotch.io
tags: [typescript, api, dev-tools, self-hosted, stable]
rating: 推薦
source: 其他
---
# Hoppscotch

## 📌 項目簡介

Hoppscotch 是開源的 API 開發工具，用來組請求、送請求、看回應與寫測試，定位是 Postman、Insomnia 的開源替代品。打開 hoppscotch.io 就能直接在瀏覽器使用，不用先安裝或註冊；要同步與團隊協作時再登入。除了網頁版，另有 Windows、macOS、Linux 桌面版與命令列工具，也能用 Docker 自架整套服務。

## ✨ 主要功能

- **核心特色**：
  - 協定支援：REST（含自訂 HTTP method）、GraphQL、WebSocket、Server-Sent Events、Socket.IO、MQTT。
  - 集合與資料夾可巢狀整理，能匯入 cURL，也能匯出成檔案或 GitHub gist。
  - 環境變數、Pre-request script 與 Post-request test，腳本用 JavaScript 撰寫。
  - 驗證方式涵蓋 Basic、Bearer Token、OAuth 2.0 與 OIDC。
  - 可產生 10 種以上語言與框架的請求程式碼片段。
  - 工作區分個人與團隊；團隊支援角色權限與雲端同步。
- **技術亮點**：monorepo 架構，以 TypeScript 為主、前端用 Vue。網頁版是 PWA，可安裝到桌面並離線開啟。桌面版以 Tauri 建置，沿用同一套網頁前端。
- **使用方式**：
  - 網頁版：在 hoppscotch.io 輸入網址、選 method、按 Send。
  - CLI：`hopp test` 依序執行集合裡的請求與測試腳本，可輸出 JUnit 報告，適合放進 CI。

## 🎯 使用場景

- **適用情況**：
  - 臨時測一支 API，不想安裝或登入大型桌面軟體。
  - 團隊要共用集合與環境設定，但資料不能放到第三方雲端，改用自架。
  - CI 裡要跑 API 回歸測試，用 CLI 執行集合並收 JUnit 報告。
- **目標用戶**：後端與前端開發者、QA 工程師、需要共用 API 集合的團隊。
- **實際應用**：前端開發時對照後端 API 的實際回應；把常用請求整理成集合，交接給新成員。

## ⚖️ 優劣分析

**優點**

- 上手門檻低：網頁版開了就能用，介面簡潔。
- 協定涵蓋廣，WebSocket、SSE、MQTT 這類即時協定也內建。
- 社群版採 MIT 授權，可完整自架，資料留在自己的主機。
- 發版規律：版本號依年月命名，近幾個月每月都有正式版。

**限制**

- 瀏覽器版受 CORS 限制，打本機或未開放 CORS 的 API 時，要裝瀏覽器擴充或透過 proxy。桌面版依架構推論不受此限（未實測）。
- 官方 proxy 由 Hoppscotch 代管，請求會經過第三方；在意的話要自架 proxy 或改用擴充。
- 自架需要 PostgreSQL 與一份 `.env` 設定，比打開網頁版多一些維運工作。
- 部分功能屬於付費版：自架企業版（Enterprise Edition）才有 SAML SSO、稽核紀錄、網域白名單等功能；雲端版的團隊工作區、API 文件發布、API mock 等列在付費方案。

**替代方案**

- **Postman**：功能與生態最完整，但以雲端帳號為中心，進階功能要付費。
- **Insomnia**：桌面為主的 API 客戶端，同樣支援 REST 與 GraphQL（未實測）。
- **Bruno**：集合以純文字檔存在專案目錄，可直接用 git 管理（未實測）。
- **Thunder Client**：VS Code 擴充套件，不必離開編輯器（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 免安裝：直接使用 hoppscotch.io。
  - 桌面版：提供 macOS（`.dmg`）、Windows（`.msi`、免安裝 `.zip`）、Linux（`.deb`、`.AppImage`）。
  - CLI：`npm i -g @hoppscotch/cli`，需要 Node.js 22 以上。
  - 自架：用 Docker 跑 All-In-One 映像檔 `hoppscotch/hoppscotch`，或拆成 frontend、backend、admin 三個映像檔；另提供 Helm chart。都需要一個 PostgreSQL。
- **文檔品質**：官方文件站 docs.hoppscotch.io 涵蓋功能說明、桌面版、CLI 與自架流程，結構清楚。README 只列功能清單，細節都導向文件站。
- **社群活躍度**：
  - 數百名貢獻者，最近一個月內有正式版發布。
  - 提問管道有 GitHub Discussions、Discord 與 Telegram。
- **授權條款**：社群版（Community Edition）是 MIT。企業版採 open-core 模式，需付費授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 協定、腳本、集合、CLI 齊全；SSO、稽核等企業功能在付費版 |
| 易用性 | 5 | 網頁版免安裝即用，介面直觀 |
| 文檔品質 | 4 | 文件站完整，自架設定項目多，需要仔細讀 |
| 社群活躍度 | 5 | 貢獻者多，每月發版 |
| 長期前景 | 4 | 有公司營運與付費方案支撐；核心功能維持開源 |

- **推薦指數**：推薦。開源 API 客戶端裡完成度高、上手最快的選擇之一，網頁、桌面、CLI 與自架都有官方支援。需要 SSO 或稽核紀錄的組織，要評估企業版的費用。
- **適合對象**：想找 Postman 替代品的個人開發者，以及需要自架、讓 API 集合留在內部的團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/hoppscotch/hoppscotch)
- [README](https://github.com/hoppscotch/hoppscotch#readme)
- [官方網站](https://hoppscotch.io)
- [官方文件](https://docs.hoppscotch.io)
- [自架入門（社群版與企業版比較）](https://docs.hoppscotch.io/documentation/self-host/getting-started)
- [社群版安裝與建置](https://docs.hoppscotch.io/documentation/self-host/community-edition/install-and-build)
- [桌面版](https://docs.hoppscotch.io/documentation/clients/desktop)
- [CLI](https://docs.hoppscotch.io/documentation/clients/cli/overview)
- [定價](https://hoppscotch.com/pricing)
- [2026.11.0 release](https://github.com/hoppscotch/hoppscotch/releases/tag/2026.11.0)
