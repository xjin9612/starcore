---
title: Rybbit
summary: 不用 Cookie 的開源網站與產品分析工具，有漏斗、留存、使用者旅程與 session replay，可自架
discovered: 2026-02-01
repo: rybbit-io/rybbit
homepage: https://rybbit.com
tags: [typescript, data, self-hosted, stable]
rating: 推薦
source: 其他
---
# Rybbit

## 📌 項目簡介

Rybbit 是開源的網站與產品分析工具，定位是 Google Analytics 的替代品，主打比 GA4 直覺、不用 Cookie。網站嵌入追蹤腳本後，就能看到工作階段、不重複使用者、頁面瀏覽、跳出率等基本指標。進階功能有漏斗、留存、使用者旅程、session replay 與錯誤追蹤，比多數「輕量隱私分析」工具多一截。官方提供付費的雲端版，也可以免費自架。

## ✨ 主要功能

- **核心特色**：
  - 基本指標：工作階段、不重複使用者、頁面瀏覽、跳出率、停留時間，有即時儀表板。
  - 產品分析：目標（goals）、漏斗、留存、使用者旅程、使用者檔案與工作階段明細。
  - Session replay 與錯誤追蹤。
  - 自訂事件可帶 JSON 屬性，篩選維度超過 15 種。
  - 地理位置細到國家、地區、城市，有地圖視覺化（3D 地圖需要 Mapbox token）。
  - 公開儀表板、組織與不限數量的網站。
- **技術亮點**：
  - 前端用 Next.js（React），後端用 Fastify，全部是 TypeScript。
  - 事件資料存在 ClickHouse，帳號與設定存在 PostgreSQL，另用 Redis，自架時由 Caddy 處理 HTTPS。
- **使用方式**：在雲端版或自架的後台新增網站，把追蹤腳本貼進網頁即可開始收集資料。

## 🎯 使用場景

- **適用情況**：
  - 想停用 Google Analytics，改用不需要 Cookie 同意橫幅的分析工具。
  - 除了流量，也想看漏斗、留存與使用者行為，又不想同時跑好幾套工具。
  - 要把分析資料留在自己的主機上。
- **目標用戶**：網站經營者、部落客、SaaS 與產品團隊、獨立開發者。
- **實際應用**：自架 Rybbit 追蹤多個網站，用漏斗看註冊流程在哪一步流失，用 session replay 找出使用者卡住的地方。

## ⚖️ 優劣分析

**優點**

- 介面直覺，基本指標一頁看完。
- 功能範圍廣：同時涵蓋網站分析與產品分析。
- 不使用 Cookie；官網宣稱符合 GDPR 與 CCPA，實際合規仍要依自己的使用方式判斷。
- 自架有一鍵設定腳本，連 HTTPS 都自動處理。

**限制**

- 專案 2025 年 1 月才建立，歷史比 Plausible、Umami、Matomo 短。
- 自架元件多（ClickHouse、PostgreSQL、Redis），官方建議至少 2GB RAM；ARM 主機必須是 ARMv8.2-A 以上才能跑 ClickHouse。
- Web Vitals 只在雲端版提供。
- 雲端版沒有免費方案，只有 7 天試用；session replay 只在 Pro 以上方案。
- 追蹤腳本官網標示約 11 KB，比主打極小腳本的工具大。

**替代方案**

- **Plausible**：成熟的隱私分析工具；README 指出它的自架社群版功能比雲端版少（未實測）。
- **Umami**：輕量、自架簡單，產品分析功能較少（未實測）。
- **Matomo**：功能最完整的開源分析平台，介面與部署都較重（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 雲端版：到官網註冊，按流量分 Standard、Pro、Enterprise 方案。
  - 自架：在有網域的 VPS 上 clone repo，執行 `./setup.sh your.domain.name`，再到 `/signup` 建立管理員帳號；官方測試環境是 Ubuntu 24 LTS。
  - 需要 Docker Engine，網域必須用 HTTPS，否則瀏覽器會擋追蹤腳本。
- **文檔品質**：官方文件站涵蓋自架、設定與使用方式，另有線上 demo，顯示真實網站的資料。
- **社群活躍度**：
  - 數十名貢獻者，固定發版，2026 年每一到兩個月有一個版本。
  - 有 Discord 社群。
- **授權條款**：AGPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 網站與產品分析都有；Web Vitals 限雲端版 |
| 易用性 | 5 | 介面直覺，自架有一鍵腳本 |
| 文檔品質 | 4 | 自架步驟清楚，有線上 demo |
| 社群活躍度 | 3 | 開發活躍，但專案年輕、貢獻者不多 |
| 長期前景 | 4 | 有付費雲端版支撐開發；歷史還短 |

- **推薦指數**：推薦。想用一套開源工具同時處理隱私友善的流量分析與產品分析時，Rybbit 功能範圍廣、上手也快；只要基本流量統計、主機資源有限時，Umami 這類更輕量的工具可能更合適。
- **適合對象**：要取代 Google Analytics、同時想看漏斗與留存的網站經營者與產品團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/rybbit-io/rybbit)
- [README](https://github.com/rybbit-io/rybbit#readme)
- [官方網站](https://rybbit.com)
- [官方文件](https://rybbit.com/docs)
- [自架說明](https://rybbit.com/docs/self-hosting)
- [價格方案](https://rybbit.com/pricing)
- [docker-compose.yml](https://github.com/rybbit-io/rybbit/blob/master/docker-compose.yml)
