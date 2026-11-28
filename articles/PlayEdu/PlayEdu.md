---
title: PlayEdu
summary: 可自架的企業內訓平台，開源版提供影片課程、部門與學員管理和學習進度追蹤
discovered: 2026-10-16
repo: PlayEdu/PlayEdu
homepage: https://www.playeduos.com
tags: [java, react, self-hosted, stable]
rating: 可參考
source: 其他
---
# PlayEdu

## 📌 項目簡介

PlayEdu 是杭州白書科技開發的企業培訓系統，讓公司在自己的主機上架設內部的線上學習平台。管理員上傳影片課程並指派給部門，員工在電腦或手機上觀看，系統記錄每個人的學習進度。專案採開源版加商業版的模式：開源版提供基礎的影片培訓功能；考試、文件課件、積分、證書等進階功能在付費的企業版。

## ✨ 主要功能

- **核心特色**（開源版）：
  - 部門與學員管理，課程可依部門指派；支援 LDAP 同步組織與帳號。
  - 線上影片課程，課時以影片為單位，另可附加附件供下載。
  - 學員學習進度追蹤，後台有數據概覽、學習排行與資源統計。
  - 影片庫、圖片庫、附件庫，檔案存放在私有的物件儲存 bucket，以動態產生的網址存取。
  - 學員端分 PC 與 H5 兩套介面。
- **只在企業版的功能**：文件庫與線上預覽、音訊庫、試題庫與試卷（線上考試）、學習任務與考試任務、線下課、證書、積分激勵、學員與學習紀錄匯出，以及企業微信、釘釘、飛書整合。
- **技術亮點**：後端是 Spring Boot 3 與 MySQL，前端是 React 18，前後端分離。2.0 起移除 Redis 依賴，改用記憶體快取。
- **使用方式**：用 Docker Compose 啟動後，在管理後台（預設 9900 埠）上傳影片、建立課程並指派部門，學員從 PC 端（9800 埠）或 H5 端（9801 埠）登入學習。

## 🎯 使用場景

- **適用情況**：
  - 公司要放內部教育訓練影片，影片不能放到公開平台。
  - 需要知道誰看完了哪些課程，例如新人訓練或法規宣導。
  - 已有 LDAP，想讓員工用公司帳號登入。
- **目標用戶**：中小企業的 HR 與內訓負責人、要替客戶架設培訓平台的開發團隊。
- **實際應用**：新人到職時指派一組必修影片課程，主管在後台查看完成率。

## ⚖️ 優劣分析

**優點**

- 部署簡單：一份 Docker Compose 就能起來。
- 介面現代，管理後台與學員端分工清楚。
- 2.0 起不需要 Redis，執行依賴少。
- 支援 LDAP，可接公司既有帳號系統。

**限制**

- 開源版功能精簡，只有影片課程；需要考試、文件預覽或證書時，要買企業版或自行開發。
- 儲存走 S3 相容 API，官方說明支援阿里雲 OSS 與騰訊雲 COS；2.0 移除了 MinIO 本地儲存方案。改接其他 S3 相容服務在設定上可行（依程式碼推論，未實測），完全離線部署前要先確認。
- 1.x 無法直接升級到 2.x，資料表結構不相容。
- README 在 Apache-2.0 之外另訂使用須知：修改程式碼要加註說明，且必須保留「Designed By PlayEdu」等版權標示。這些條款與 Apache-2.0 的關係不確定，商用前建議確認。
- 貢獻者少，主要由公司團隊維護；最新的 GitHub release 停在 2026 年 5 月，CHANGELOG 已有 2.3 但未發布 release。
- 文件與介面以簡體中文為主。

**替代方案**

- **Moodle**：老牌開源 LMS，功能完整、外掛多，學習成本較高（未實測）。
- **Open edX**：大型 MOOC 平台，適合課程量大的情境，部署較重（未實測）。
- **Canvas LMS**：以學校教學為主的開源 LMS（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Docker：clone repo 後執行 `docker compose up -d`，會建置應用程式並啟動 MySQL。預設管理員帳號是 `admin@playedu.xyz`，上線前要改密碼與 `.env` 裡的 JWT 金鑰、資料庫密碼。
  - 手動部署：依官方的開源版維護手冊。
  - 上傳檔案前要在後台設定 S3 儲存，bucket 必須設成私有。
- **文檔品質**：README 只有快速上手；部署細節在官網的開源版維護手冊。開源版的功能說明不多，與企業版的差異要看後台「授權」頁面的對照表。
- **社群活躍度**：
  - 貢獻者少，提交集中在少數維護者；近幾個月仍有安全性修正。
  - 安全問題可寄信給官方回報。
- **授權條款**：Apache-2.0，另附 README 的使用須知（保留版權標示、修改要加註）。企業版是買斷制授權，官網未公開價格。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 3 | 開源版只有影片課程與進度追蹤，考試等功能在企業版 |
| 易用性 | 4 | Docker Compose 一次啟動，後台操作直觀 |
| 文檔品質 | 3 | README 精簡，部署手冊在官網 |
| 社群活躍度 | 2 | 貢獻者少，release 間隔長 |
| 長期前景 | 3 | 由公司維護並有商業版支撐，但開源版功能增加緩慢 |

- **推薦指數**：可參考。想快速架一個只放影片的內訓平台時好上手；需要考試、文件課件等完整 LMS 功能時，開源版不夠，要評估企業版或 Moodle 這類方案。
- **適合對象**：只需要影片課程與學習追蹤的中小企業，或打算以它為基礎二次開發的團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/PlayEdu/PlayEdu)
- [README](https://github.com/PlayEdu/PlayEdu#readme)
- [官方網站](https://www.playeduos.com)
- [企業版功能](https://www.playeduos.com/function.html)
- [開源版部署文件](https://faq.playeduos.com/opensource-maintenance-handbook/article/t08o2iHfLR)
- [CHANGELOG](https://github.com/PlayEdu/PlayEdu/blob/main/CHANGELOG.md)
- [開源版與企業版功能對照（後台授權頁原始碼）](https://github.com/PlayEdu/PlayEdu/blob/main/playedu-admin/src/pages/licensing/index.tsx)
- [compose.yml](https://github.com/PlayEdu/PlayEdu/blob/main/compose.yml)
