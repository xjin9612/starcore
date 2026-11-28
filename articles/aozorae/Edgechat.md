---
title: EdgeChat
summary: 部署在自己 Cloudflare 帳號上的團隊聊天系統，不用常駐伺服器，可與 Telegram 群組雙向橋接
discovered: 2026-09-06
repo: aozorae/Edgechat
homepage: https://echat.azora.top
tags: [vue, javascript, fullstack, self-hosted, beta]
rating: 可參考
source: 其他
---
# EdgeChat

## 📌 項目簡介

EdgeChat 是完全跑在 Cloudflare 上的自架團隊聊天系統，有群組、私訊、語音、檔案與管理後台。它要解決的問題很具體：想要資料自持的團隊聊天，又不想為 Rocket.Chat、Mattermost 養一台常駐伺服器與資料庫。整套系統部署在使用者自己的 Cloudflare 帳號，用 Workers、D1、KV、R2 與 Durable Objects 組成，透過 GitHub Actions 部署與更新。另一個特色是 Telegram 雙向橋接，Telegram 群的成員不必註冊也能參與討論。

## ✨ 主要功能

- **核心特色**：
  - 公開群組、私有群組與一對一私訊；支援語音訊息、檔案與圖片。
  - 私訊可一對一語音通話，預設 P2P 直連，失敗時改走 TURN 中繼。
  - Telegram 雙向橋接：群組可綁定 Telegram 群，文字、圖片、影片、語音、檔案雙向同步；私訊不進橋接。2.8.0 起只轉發本站帳號的原創訊息，不會跨橋擴散。
  - 跨實例互聯：兩個獨立部署的 EdgeChat 可綁定同一個群組，邀請碼一次性、10 分鐘有效，雙方管理員確認後生效。
  - WebMCP 站點工具：相容的 AI 客戶端可以登入站點、查詢會話、讀寫訊息。
  - 邀請制：不開放自助註冊，由管理員建立帳號或發邀請；有永久與定時封禁。
  - 訊息預設保留 30 天，由每日排程分批刪除，`MESSAGE_RETENTION_DAYS` 可調整。
- **技術亮點**：
  - 前端 Vue 3 + Vite，後端 Cloudflare Workers + Hono；即時連線用 Durable Objects 與 WebSocket Hibernation，資料在 D1，session 在 KV，檔案在 R2（也可改接 S3 相容儲存）。
  - 新訊息正文與新附件用 AES-256-GCM 做伺服端靜態加密；金鑰版本化，可增量輪換，舊密文依信封裡的 key ID 解密。
  - 管理後台不提供訊息正文的搜尋或檢視入口，只顯示數量等統計。
  - `Sync Upstream` 工作流每天檢查兩次上游，只自動合併標記為 stable 或 security 的更新並觸發部署。
- **使用方式**：fork repo，設定 Cloudflare API token、Account ID 與管理員帳密等 Repository Secrets，在 Actions 執行 `00 Deploy Worker`。官方另有線上 demo，所有 API 在瀏覽器記憶體中模擬，不連真實後端。

## 🎯 使用場景

- **適用情況**：
  - 小團隊或社群需要獨立的網頁聊天空間，預算與維運人力都很少。
  - 已經在用 Cloudflare，想把聊天服務也放在同一個帳號下。
  - 社群原本在 Telegram，想多開一個網頁入口，兩邊訊息互通。
- **目標用戶**：獨立開發者、小團隊的技術負責人、想自架聊天又不想管伺服器的人；也適合當作 Workers、D1、Durable Objects、R2 組合的實戰範例。
- **實際應用**：專案團隊內部溝通；社群網站的站內聊天，並與既有 Telegram 群並行運作。

## ⚖️ 優劣分析

**優點**

- 架構清楚，各 Cloudflare 元件分工明確，不需要維護主機。
- 部署路徑完整：GitHub Actions、手動 `wrangler` 部署與 Docker 都有文件；沒有預設管理員密碼，首次部署要自己設定。
- 加密的說明很誠實：README 明寫這是伺服端加密，不是端對端加密，部署者與 Cloudflare 執行環境仍要被信任。
- 功能更新快，CHANGELOG 版本號清楚。
- Telegram 橋接與跨實例互聯在同類自架方案裡少見。

**限制**

- 不是端對端加密；啟用加密前的歷史訊息維持明文，不會回填。
- 金鑰管理有風險：用 `apply_encryption_keyring` 手動覆蓋時，刪掉仍被引用的舊 key，對應的歷史密文會永久無法讀取。
- 後台刻意不看訊息正文，需要稽核或合規調閱時不夠用。
- 深度綁定 Cloudflare，換平台的成本高。官方文件沒有說明 Cloudflare 免費方案能撐多大的使用量（不確定）。
- Android 客戶端是包住網頁介面的 Capacitor App，目前是 beta，不含 FCM 推播，App 停止時不保證即時通知；README 只提供 Android 客戶端，iPhone 要用 PWA。
- 專案 2026 年 4 月才建立，絕大多數 commit 來自作者一人。
- README 連到的 `TECHNICAL.md` 不在 repo 裡，連結失效。

**替代方案**

- **Rocket.Chat、Mattermost**：功能與生態成熟得多，但要維護常駐伺服器與資料庫（未實測）。
- **Zulip**：以 topic 組織對話，同樣要自架伺服器（未實測）。
- **Matrix（Synapse 等）**：開放協定、支援端對端加密，維運複雜度高（未實測）。
- **Slack、Discord**：不用維運，但資料放在第三方。

## 🛠️ 項目支援

- **安裝方式**：
  - 建議用 GitHub Actions：fork 後設定 Secrets，執行 `00 Deploy Worker`；推送到 `master` 或 `main` 也會觸發部署。
  - 手動部署用 `npm run deploy`，非互動環境要先設 `CLOUDFLARE_API_TOKEN`。
  - Docker 版用 `docker-start.sh` 啟動，在容器內以 wrangler 的本機模式建資料庫（依 `DOCKER.md` 的指令推論，它在本機模擬 Cloudflare 環境）。
  - Android APK 從 GitHub Releases 下載，首次登入時填自己的服務網址。
- **文檔品質**：README 有簡中、英文、日文三版；另有文件站，涵蓋快速開始、Actions 部署、Android 客戶端；repo 的 `docs/` 有管理員初始化、自動更新、登入驗證、S3 儲存等說明。內容齊全，個別連結失效。
- **社群活躍度**：
  - 最近一週內仍有多次功能更新。伺服器版本只記在 CHANGELOG，GitHub Releases 目前只放 Android 的 beta 版。
  - 歡迎 Pull Request，已有少數外部貢獻；另有 Telegram 社群與 GitHub Discussions。
- **授權條款**：GPL-3.0-or-later；散布修改版時必須提供對應原始碼。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 群組、私訊、語音、檔案、橋接都有；缺視訊與 iOS App |
| 易用性 | 4 | Actions 一鍵部署；仍要自己準備 Cloudflare token 與 Secrets |
| 文檔品質 | 4 | 三語 README 加文件站，加密與金鑰說明清楚；個別連結失效 |
| 社群活躍度 | 3 | 更新頻繁，但主要靠作者一人 |
| 長期前景 | 3 | 專案年輕、綁定 Cloudflare，維護者規模小 |

- **推薦指數**：可參考。對已經在用 Cloudflare、想低成本自架聊天的小團隊，它是很省事的選擇，Telegram 橋接也實用。專案還年輕、主要靠一人維護，又綁定單一平台，不建議當作重要團隊的唯一溝通管道。
- **適合對象**：熟悉 Cloudflare 的小團隊與社群；想學 Workers、Durable Objects、D1、R2 完整組合的開發者。需要端對端加密、合規稽核或 iOS 原生 App 的團隊不適合。

## 🔗 參考來源

- [GitHub repo](https://github.com/aozorae/Edgechat)
- [README](https://github.com/aozorae/Edgechat#readme)
- [官方文件站](https://echat.azora.top)
- [快速開始](https://echat.azora.top/guide/getting-started.html)
- [線上 demo](https://edgechat-demo.wcjxxgaq.workers.dev)
- [CHANGELOG](https://github.com/aozorae/Edgechat/blob/master/CHANGELOG.md)
- [DOCKER.md](https://github.com/aozorae/Edgechat/blob/master/DOCKER.md)
- [自動更新說明](https://github.com/aozorae/Edgechat/blob/master/docs/auto-update.md)
- [Android 0.2.0-beta.1 release](https://github.com/aozorae/Edgechat/releases/tag/android-v0.2.0-beta.1)
