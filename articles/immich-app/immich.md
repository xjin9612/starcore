---
title: Immich
summary: 自架的照片與影片管理平台，有手機自動備份、人臉辨識與 AI 搜尋，是 Google Photos 的開源替代品
discovered: 2026-02-14
repo: immich-app/immich
homepage: https://immich.app
tags: [typescript, self-hosted, stable, production, favorites]
rating: 必備
source: 其他
---
# Immich

## 📌 項目簡介

Immich 是自架的照片與影片管理平台，定位是 Google Photos、iCloud Photos 的替代品，照片與索引資料都放在自己的主機上。它提供 iOS、Android App 自動備份，網頁與 App 都能瀏覽、搜尋、分享相簿。人臉辨識與 CLIP 語意搜尋在自己的伺服器上執行，不需要把照片送到第三方雲端。2025 年 10 月的 v2.0.0 是第一個官方宣告的穩定版，之後持續發版。

## ✨ 主要功能

- **核心特色**：
  - 手機 App 自動備份與背景備份，可只選特定相簿，重複的檔案不會重複上傳。
  - 依 EXIF、物件、人臉與 CLIP 語意搜尋，例如用文字描述找照片。
  - 人臉辨識與分群、地圖檢視、「x 年前的今天」回憶。
  - 多使用者、共享相簿、公開分享連結、伴侶共享（Partner Sharing）。
  - 支援 RAW 格式、Live Photo／Motion Photo、360 度照片、照片堆疊、標籤與資料夾檢視。
  - OAuth 登入與 API key，可接第三方工具。
- **技術亮點**：
  - 伺服器用 NestJS（TypeScript），網頁用 SvelteKit，手機 App 用 Flutter。
  - 機器學習（人臉辨識、CLIP）在獨立的 container 執行，可以關掉或改用硬體加速。
  - 資料庫是 PostgreSQL，向量搜尋用 VectorChord 擴充。
- **使用方式**：用 Docker Compose 啟動伺服器，在手機 App 填入伺服器網址並登入，開啟備份即可。官方有線上 demo，手機 App 也能直接連 demo 伺服器試用。

## 🎯 使用場景

- **適用情況**：
  - 想離開 Google Photos、iCloud 等雲端相簿，又不想失去自動備份與搜尋功能。
  - 家庭成員各自有帳號，同時共享部分相簿。
  - 已有 NAS 或 home lab，想把照片集中在自己的儲存空間。
- **目標用戶**：重視隱私的個人與家庭、NAS 使用者、照片量大的攝影愛好者。
- **實際應用**：在 NAS 上部署 Immich，全家手機自動備份到 NAS，再用人臉與文字搜尋找舊照片。

## ⚖️ 優劣分析

**優點**

- 功能與使用體驗接近 Google Photos，手機與網頁功能齊全。
- AI 功能在本機執行，照片不離開自己的主機。
- 開發非常活躍：最近一個月內有多個正式版與 release candidate。
- 文件完整，涵蓋安裝、升級、硬體加速與各種 NAS 平台。

**限制**

- 硬體需求不低：官方文件建議最少 6GB RAM、2 核心，建議 8GB、4 核心；只有 4GB 時要關掉機器學習。
- 資料庫必須放在本機磁碟（建議 SSD），文件明確要求不能放在任何網路共享上。
- Immich 不是備份方案：README 置頂提醒要照 3-2-1 原則另外備份照片。
- 主版本升級會有破壞性變更：v3.0.0 附遷移指南，官方說明多數變更影響的是串接 API 的第三方工具，一般使用者照常更新即可。
- 官方強烈不建議在非 Linux 系統上跑 Docker，也不建議在 LXC 裡跑 Docker。

**替代方案**

- **PhotoPrism**：同樣自架，著重瀏覽與分類，手機備份要靠第三方 App（未實測）。
- **Nextcloud（Photos／Memories）**：已經用 Nextcloud 時可以整合在同一套系統裡（未實測）。
- **Synology Photos**：Synology NAS 內建，不用自己維護 container，但綁定 Synology 硬體。

## 🛠️ 項目支援

- **安裝方式**：
  - 官方建議 Docker Compose（需要 Compose v2 的 `docker compose`），下載官方的 `docker-compose.yml` 與 `.env` 後啟動。
  - 文件另列 Kubernetes、Portainer，以及社群維護的 Unraid、TrueNAS、Synology、QNAP 安裝方式；安裝腳本標為實驗性。
  - 平台支援 amd64 與 arm64。
- **文檔品質**：官方文件站結構清楚，有需求說明、安裝、升級與遷移指南，另有 API 文件與線上 demo。
- **社群活躍度**：
  - 上千名貢獻者，發版頻繁，v3 起正式版之前會先發 release candidate。
  - 有 Discord 社群，翻譯透過 Weblate 進行，README 有正體中文版本。
- **授權條款**：AGPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 備份、搜尋、人臉、分享、多使用者都有，接近商業相簿服務 |
| 易用性 | 4 | Docker Compose 安裝簡單；硬體與儲存配置有要求 |
| 文檔品質 | 4 | 官方文件完整，升級與遷移都有說明 |
| 社群活躍度 | 5 | 貢獻者多、發版頻繁 |
| 長期前景 | 5 | 已宣告穩定版，主版本升級有遷移指南與 release candidate |

- **推薦指數**：必備。在自架照片管理這個類別裡，功能、體驗與活躍度都是首選；只要硬體符合需求並另外做好備份，就可以直接導入。
- **適合對象**：想把家庭照片從雲端相簿搬回自己主機的個人與家庭，特別是已有 NAS 或 home lab 的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/immich-app/immich)
- [README](https://github.com/immich-app/immich#readme)
- [官方網站](https://immich.app)
- [官方文件](https://docs.immich.app/)
- [硬體與系統需求](https://docs.immich.app/install/requirements)
- [v2.0.0 release notes（第一個穩定版）](https://github.com/immich-app/immich/releases/tag/v2.0.0)
- [v3.0.0 release notes](https://github.com/immich-app/immich/releases/tag/v3.0.0)
- [v3 遷移指南](https://immich.app/blog/v3-migration)
