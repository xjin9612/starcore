---
title: AppFlowy
summary: 以 Flutter 與 Rust 寫成的 Notion 替代品，可離線本機使用；自架伺服器已改為閉源商業授權
discovered: 2026-11-28
repo: AppFlowy-IO/AppFlowy
homepage: https://appflowy.com
tags: [multi-lang, desktop, mobile, self-hosted, stable]
rating: 可參考
source: 社群
---
# AppFlowy

## 📌 項目簡介

AppFlowy 是以 Notion 為對照的工作空間應用程式，把文件、wiki、資料庫與看板放在同一個地方。客戶端以 Flutter 寫介面、Rust 寫核心，提供桌面、行動與網頁版。它主打資料由自己掌控：可以完全離線使用本機工作空間，也可以接官方雲端或自架伺服器。客戶端是 AGPL-3.0 開源；自架用的伺服器（AppFlowy Cloud）已改為 open-core，目前維護的版本是閉源的商業授權。專案由新加坡公司 AppFlowy Pte. Ltd. 開發。

## ✨ 主要功能

- **核心特色**：
  - 區塊式文件編輯器、巢狀頁面與 wiki 結構。
  - 資料庫：Grid、Board、Calendar、Gallery、List 等檢視，支援關聯、公式與篩選；0.15.0 起加入跨資料庫的 Dashboard 與圖表。
  - 協作：即時共同編輯、留言、版本歷史、發布頁面；需要連上雲端或自架伺服器。
  - Vault 工作空間：資料存在本機，不需登入，可搭配本機 AI 離線使用。
  - AI：寫作輔助、摘要、對工作空間提問；可用雲端模型，也可透過 Ollama 或 LM Studio 跑本機模型。
- **技術亮點**：
  - Flutter 與 Rust 共用一套程式碼支援多平台，桌面版是原生應用程式，不是網頁包殼。
  - 自架伺服器內建 MCP 服務，讓 Claude、ChatGPT、Cursor 等 AI 應用程式存取工作空間。
- **使用方式**：下載桌面版後建立 Vault 工作空間就能在本機使用；要多人協作時，登入官方雲端或連到自架伺服器。

## 🎯 使用場景

- **適用情況**：
  - 個人筆記與知識庫，想要離線可用、資料不上雲。
  - 想用本機模型做 AI 摘要與問答，不把內容送到第三方 AI 服務。
  - 組織有資料主權要求，需要在內部網路部署協作工作空間，且願意付費取得自架授權。
- **目標用戶**：重視隱私的個人使用者、想離開 Notion 的小團隊、需要私有部署的企業。
- **實際應用**：在筆電上用 Vault 工作空間管理筆記與待辦，搭配 Ollama 對筆記提問；團隊則用官方雲端的 Pro 方案共同維護 wiki 與專案看板。

## ⚖️ 優劣分析

**優點**

- 個人本機使用免費，不需帳號，可完全離線，資料存在自己的電腦。
- 原生桌面與行動應用程式，涵蓋 macOS、Windows、Linux、iPhone 與 Android。
- 本機 AI 可透過 Ollama 使用，官方說明本機 AI 免費。
- 發版頻繁：2026 年 10 月到 11 月間發布了 0.14.8 到 0.15.1 多個版本。

**限制**

- 自架伺服器不再是開源：舊的 AGPL 版 `AppFlowy-Cloud` repo 已封存，官方要求改用閉源的 `AppFlowy-SelfHost-Commercial`。它的授權協議禁止複製、修改與散布，並以 license key 綁定伺服器。
- 自架免費方案只有 1 個使用者席位，加最多 3 位訪客編輯者；多人協作需要付費方案。
- 公開 repo 的原始碼落後於發布版：`main` 的版本號是 0.11.4，最近的程式碼修改在 2026 年 3 月，之後只有 README 與翻譯的提交；release 已到 0.15.1。官方表示會「稍後」把 Flutter 程式碼合併回公開 repo。依此推論，現在從原始碼建置拿不到最新功能。
- 自架元件多：官方 compose 包含 nginx、PostgreSQL（pgvector）、Redis、MinIO、GoTrue 認證、Cloud、Worker、Search、AI、MCP、Web 與 Admin 等服務。
- 自架的 AI 功能需要啟用 AI 的商業授權，並自備 OpenAI、Anthropic 等模型供應商的 API key。
- 與 Notion 的功能差距：官方比較頁承認 Notion 在地圖檢視與整合生態較強；第三方整合數量、API 與範本庫的差距未實測。

**替代方案**

- **Notion**：功能與整合生態最完整的 SaaS，不能自架。依成員數計價。
- **AFFiNE**：同樣以 Notion 替代品定位，結合文件與白板（未實測）。
- **Outline**：團隊 wiki 與知識庫，可自架（未實測）。
- **Obsidian**：本機 Markdown 筆記，外掛生態大，沒有資料庫式協作（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 桌面版：GitHub Releases 提供 macOS（Apple Silicon、Intel、Universal）、Windows x64 與 Linux x86_64（AppImage、deb、rpm）；另有 Flathub 與 Snapcraft。
  - 行動版：App Store（iPhone）與 Play Store（Android 10 以上，不支援 ARMv7）。
  - 官方雲端：註冊即用。價格頁列出 Personal 免費（100 MB 儲存空間、7 天版本歷史），Pro 每位成員每月 12 美元（年繳）或 16 美元（月繳）。
  - 自架：clone `AppFlowy-SelfHost-Commercial`，複製 `deploy.env` 成 `.env` 後執行 `docker compose up -d`；另有 Helm 與 Docker Swarm 的部署檔。官方的硬體建議是同時在線 100 人用 4 vCPU、16 GiB RAM 的單機。客戶端 0.15.x 要求伺服器 v0.19.10 以上。
- **文檔品質**：使用者指南、自架教學與 YouTube 影片齊全；自架 repo 的 `docs/` 有認證、SSO、備份、AI 模型設定與硬體規劃文件，內容詳細。自架付費方案的價格頁無法讀取內容，各方案價格不確定。
- **社群活躍度**：
  - 數百名貢獻者，有 Discord、論壇與 Reddit 社群。
  - 發版頻繁，但公開 repo 的程式碼提交在 2026 年幾乎停止，外部貢獻的管道不確定。
- **授權條款**：
  - 客戶端（本 repo）與 AppFlowy-Web：AGPL-3.0。
  - 自架伺服器：AppFlowy Self-Hosted Commercial License，閉源，以年為期、綁定伺服器。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 文件、資料庫、Dashboard、AI 與行動版都有；整合生態不及 Notion |
| 易用性 | 4 | 本機使用即裝即用；自架元件多，多人需付費授權 |
| 文檔品質 | 4 | 使用與自架文件詳細；部分價格頁讀不到內容 |
| 社群活躍度 | 3 | 發版頻繁，但公開 repo 的開發幾乎停止 |
| 長期前景 | 3 | 有付費方案支撐；開源範圍縮小，社群版自架的前景不確定 |

- **推薦指數**：可參考。個人想要離線、本機 AI 的 Notion 式工具時值得一試。若選 AppFlowy 是為了「開源、免費自架給團隊用」，現況不符：伺服器已閉源，免費自架只有 1 個席位。
- **適合對象**：重視隱私的個人使用者，以及願意付費購買自架授權、需要資料主權的團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/AppFlowy-IO/AppFlowy)
- [README](https://github.com/AppFlowy-IO/AppFlowy#readme)
- [LICENSE（AGPL-3.0）](https://github.com/AppFlowy-IO/AppFlowy/blob/main/LICENSE)
- [官方網站](https://appflowy.com)
- [價格方案](https://appflowy.com/pricing)
- [v0.15.1 release notes](https://github.com/AppFlowy-IO/AppFlowy/releases/tag/0.15.1)
- [v0.15.0 release notes](https://github.com/AppFlowy-IO/AppFlowy/releases/tag/0.15.0)
- [AppFlowy-Cloud（已封存）](https://github.com/AppFlowy-IO/AppFlowy-Cloud)
- [AppFlowy-SelfHost-Commercial](https://github.com/AppFlowy-IO/AppFlowy-SelfHost-Commercial)
- [自架商業授權協議](https://github.com/AppFlowy-IO/AppFlowy-SelfHost-Commercial/blob/main/SELF_HOST_LICENSE_AGREEMENT.md)
- [自架硬體規劃](https://github.com/AppFlowy-IO/AppFlowy-SelfHost-Commercial/blob/main/docs/HARDWARE_SIZING.md)
- [自架 AI 模型設定](https://github.com/AppFlowy-IO/AppFlowy-SelfHost-Commercial/blob/main/docs/MODEL_CONFIG.md)
- [自架教學](https://appflowy.com/docs/Step-by-step-Self-Hosting-Guide---From-Zero-to-Production)
- [本機 AI 與 Vault 工作空間](https://appflowy.com/blog/A-Simple-Way-to-Build-a-Workspace-Powered-by-Local-AI)
- [以 Ollama 使用本機 AI](https://appflowy.com/blog/appflowy_local_ai_ollama)
- [官方的 Notion 比較頁](https://appflowy.com/compare/notion-vs-appflowy)
