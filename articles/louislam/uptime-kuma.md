---
title: Uptime Kuma
summary: 自架的服務監控工具，介面友善，支援 90 多種通知管道與公開狀態頁
discovered: 2026-11-27
repo: louislam/uptime-kuma
homepage: https://uptime.kuma.pet
tags: [javascript, devops, self-hosted, stable, production]
rating: 推薦
source: starstrata
source_url: https://xjin9612.github.io/starstrata/#/repo/louislam/uptime-kuma
---
# Uptime Kuma

## 📌 項目簡介

Uptime Kuma 是自架的服務可用性監控工具，定位類似 Uptime Robot 這類 SaaS，但資料與設定都在自己的主機上。它定期檢查網站、API、主機與容器是否正常，異常時透過 Telegram、Discord、Slack、Email 等管道通知，也能發布公開的狀態頁。作者在 README 說明開發動機：想要可自架的 Uptime Robot 替代品，而當時最接近的 Statping 已經沒有維護。

## ✨ 主要功能

- **核心特色**：
  - 監控類型多：HTTP(s)、TCP、HTTP 關鍵字、HTTP JSON 查詢、WebSocket、Ping、DNS 紀錄、Push（被動接收心跳）、Steam 遊戲伺服器、Docker 容器，另有 MQTT、SNMP（v2 起）等類型。
  - 通知管道 90 多種，涵蓋常見通訊軟體、Email 與 webhook。
  - 多個狀態頁，可對應到自己的網域。
  - 檢查間隔最短 20 秒；顯示回應時間圖表與 TLS 憑證資訊。
- **技術亮點**：前端是 Vue 3 單頁應用，前後端以 WebSocket（Socket.IO）即時更新，不靠輪詢 REST API。預設用 SQLite，v2 起支援 MariaDB。
- **使用方式**：用 Docker 啟動後，在網頁介面新增監控項目與通知設定，不需要寫設定檔。

## 🎯 使用場景

- **適用情況**：
  - 自架服務多，想集中看哪些服務掛了，並在掛掉時收到通知。
  - 需要對外公開的狀態頁，又不想付費使用 SaaS。
  - 排程工作要回報「有沒有在跑」：用 Push 監控，工作結束時打一次網址，太久沒收到就通知。
- **目標用戶**：home lab 使用者、個人開發者、小型團隊的維運。
- **實際應用**：監控自架的 NAS、網站、API 與資料庫連線，異常時發到 Telegram 群組。

## ⚖️ 優劣分析

**優點**

- 安裝簡單：一行 `docker run` 或一份 compose 檔就能用。
- 介面完成度高，新增監控、設定通知、建立狀態頁都在網頁上完成。
- 通知管道選擇多，大多不必自己寫 webhook。
- 專案活躍：v2 已穩定，v3 正在 beta，發版頻繁。

**限制**

- 單一實例：所有檢查都從部署它的那台主機發出，看不出「其他地區連不連得到」。要多地點探測，得自己部署多個實例（依架構推論，文件沒有提到內建的分散式探測）。
- 設定存在資料庫裡，沒有官方的「設定即程式碼」方式，不容易用 git 管理或在多台之間同步。
- 資料目錄不支援 NFS 這類網路檔案系統，README 明確警告要用本機目錄或 volume。
- 主版本升級有破壞性變更：v1 → v2、v2 → v3 都有遷移指南，升級前要先備份。
- 定位是可用性監控，不是指標收集或 APM；要看 CPU、記憶體等指標仍需要 Prometheus、Grafana 這類工具。

**替代方案**

- **Uptime Robot 等 SaaS**：不用自己維護，也能從多個地區探測；代價是監控資料放在第三方。
- **Gatus**：用 YAML 設定檔描述監控項目，適合想把設定放進 git 的人（未實測）。
- **Healthchecks.io**：專注在排程工作的心跳監控（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 建議用 Docker：`docker run -d --restart=always -p 3001:3001 -v uptime-kuma:/app/data --name uptime-kuma louislam/uptime-kuma:2`，或下載官方的 `compose.yaml`。
  - 不用 Docker 時需要 Node.js 20.4 以上，以 pm2 常駐；不支援 FreeBSD 等 BSD 系統。
  - 反向代理等進階安裝方式寫在 GitHub wiki。
- **文檔品質**：README 涵蓋安裝與更新的入口；細節（反向代理、更新、版本遷移）放在 GitHub wiki，內容實用但分散。另有線上 demo，資料 10 分鐘後刪除。
- **社群活躍度**：
  - 上千名貢獻者，最近一個月內有多次正式版與 v3 beta 發布。
  - open issue 與 PR 數量多，作者在 README 說明沒有時間測試所有 PR，歡迎協助測試。
  - 一般提問請到 GitHub Issues 或 Reddit 的 r/UptimeKuma；作者表示不回覆 email 提問。
  - README 提醒：Google 搜尋第一名的 uptimekuma.co 不是官方網站，官方網站是 uptime.kuma.pet。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 監控類型與通知管道齊全；缺多地點探測與設定即程式碼 |
| 易用性 | 5 | Docker 一行啟動，全部設定在網頁上完成 |
| 文檔品質 | 3 | 入門清楚，進階內容分散在 wiki |
| 社群活躍度 | 5 | 貢獻者多、發版頻繁，v3 開發中 |
| 長期前景 | 4 | 維護穩定且有贊助；主版本升級需要遷移 |

- **推薦指數**：推薦。自架可用性監控裡安裝與上手成本最低的選擇之一，適合多數小規模情境；需要多地點探測或把設定放進 git 時，要評估其他方案。
- **適合對象**：有幾個到幾十個自架服務、想要網頁介面與即時通知的個人或小型團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/louislam/uptime-kuma)
- [README](https://github.com/louislam/uptime-kuma#readme)
- [官方網站](https://uptime.kuma.pet)
- [2.0.0 release notes](https://github.com/louislam/uptime-kuma/releases/tag/2.0.0)
- [2.0.0-beta.0 release notes（MariaDB、SNMP 等 v2 新功能）](https://github.com/louislam/uptime-kuma/releases/tag/2.0.0-beta.0)
- [3.0.0-beta.1 release notes](https://github.com/louislam/uptime-kuma/releases/tag/3.0.0-beta.1)
- [通知管道清單](https://github.com/louislam/uptime-kuma/tree/master/src/components/notifications)
- [安裝說明（wiki）](https://github.com/louislam/uptime-kuma/wiki/%F0%9F%94%A7-How-to-Install)
