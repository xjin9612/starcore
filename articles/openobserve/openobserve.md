---
title: OpenObserve
summary: 以 Rust 打造的可觀測性平台，日誌、指標、追蹤與 RUM 集中在一套系統，資料存成 Parquet 放在 S3
discovered: 2026-09-15
repo: openobserve/openobserve
homepage: https://openobserve.ai
tags: [rust, devops, self-hosted, stable, production]
rating: 推薦
source: 其他
---
# OpenObserve

## 📌 項目簡介

OpenObserve（簡稱 O2）是雲原生的可觀測性平台，把日誌、指標、分散式追蹤、前端監控（RUM）與 LLM 觀測集中在同一套系統。它定位為 Datadog、Splunk、Elasticsearch 的低成本替代方案。資料以 Parquet 列式格式存放在 S3 這類物件儲存，後端用 Rust 寫成，單一執行檔就能啟動。官方宣稱儲存成本比 Elasticsearch 低 140 倍，查詢只需約四分之一的硬體；這兩個數字都是官方數據，沒有第三方驗證。

## ✨ 主要功能

- **核心特色**：
  - 日誌：全文檢索、SQL 查詢、視覺化查詢建構器。
  - 追蹤：原生支援 OpenTelemetry，有瀑布圖、火焰圖與 Service Graph。
  - 指標：用 SQL 或 PromQL 查詢，可用公式組合多個查詢。
  - 儀表板：19 種以上圖表、拖拉式面板、模板變數與地圖。
  - RUM：Core Web Vitals、錯誤追蹤與 Session Replay；v1.2.0 加入漏斗與點擊熱圖等產品分析。
  - 告警與事件：排程與即時告警、異常偵測，相關告警聚合成事件並追蹤處理狀態。
  - Pipelines：寫入時用 VRL 清洗、遮罩或減量資料，也能把日誌轉成指標。
  - LLM 觀測：追蹤模型的成本、token、延遲與錯誤率。
  - 內建 AI 助理，把自然語言轉成 SQL、VRL 或 PromQL。
  - v1.2.0 起 Continuous Profiling 與合成監控預設開啟；版本說明沒有標示哪些功能限企業版。
- **技術亮點**：
  - 計算與儲存分離：節點無狀態，資料耐久性交給 S3。
  - 分區、索引與快取：官方稱多數查詢可縮小 99% 的搜尋範圍。
  - 原生多租戶：Organization 與 Stream 是一級概念，資料彼此隔離。
  - 沒有專屬查詢語言，只用 SQL 與 PromQL。
- **使用方式**：用 Docker 啟動單機版，開 `http://localhost:5080` 登入。再用 OTLP、Fluent Bit、Vector 等既有 agent 推送資料，在網頁介面建立查詢、儀表板與告警。

## 🎯 使用場景

- **適用情況**：
  - Elasticsearch 或 ELK 的儲存成本失控，想換架構。
  - 不想同時維運 Grafana、Loki、Prometheus、Tempo 多套元件。
  - 已導入 OpenTelemetry，需要原生支援 OTLP 的後端。
  - 要監控 LLM 應用的 token 成本與延遲。
- **目標用戶**：SRE、DevOps 與平台工程團隊，以及想用一套系統涵蓋所有訊號的中小型團隊。
- **實際應用**：集中管理 Kubernetes 叢集的日誌與指標、追蹤微服務的效能瓶頸、重現前端使用者遇到的錯誤。

## ⚖️ 優劣分析

**優點**

- 部署門檻低：單一執行檔可處理 TB 級資料，HA 模式可擴展到 PB 級（官方數據）。
- 儲存放在物件儲存，適合長期保留大量日誌。
- 所有訊號在同一平台，少掉元件之間的整合與維運。
- SQL 與 PromQL 對後端與 DBA 背景的人容易上手。
- 開源版涵蓋日誌、指標、追蹤、儀表板、告警與 Pipelines，單一團隊自用功能已足夠。
- 開發活躍：v1.2.0 收錄 900 多項變更，正式版前會先發 release candidate。

**限制**

- 資料不可變：寫入後不能修改或刪除單筆，只能整段 retention 丟棄。需要刪除個資時，要事先在寫入階段遮罩（推論）。
- 開源版沒有權限控管：所有使用者都有完整權限，也沒有 SSO。RBAC、SSO 屬企業版，而且需要 HA 模式。
- 稽核日誌、跨叢集聯邦查詢、敏感資料遮罩（SDR）、查詢資源管理（QoS）也屬企業版；開源版的 Pipelines 與配額功能較陽春。
- 官方數字偏行銷：140 倍、四分之一硬體都沒有附測試條件；最大部署規模在 README 一處寫每日 2 PB 以上，FAQ 又寫 5 PB 以上。導入前要自己做 PoC。
- 生態系與外掛數量仍不及 Grafana 與 Elastic。

**開源版與企業版**

| 版本 | 授權 | 費用 | 適合 |
|---|---|---|---|
| 開源版 | AGPL-3.0 | 免費，沒有用量限制 | 個人、home lab、不需要權限控管的團隊 |
| 企業版（自架） | 商業授權（EULA） | 每日寫入 50 GB 以內免費，可商用，達到 50 GB/天時需要註冊；超過要洽詢業務 | 需要 SSO、RBAC、稽核的組織 |
| OpenObserve Cloud | 託管服務 | 定價頁列 14 天免費試用，之後依寫入量計費 | 不想自己維運的團隊 |

README 的 Quick Start 寫 Cloud 免費額度每日 50 GB，但定價頁只列 14 天試用。兩者說法不一致，以官方定價頁為準，實際額度未實測。

**替代方案**

- **Grafana LGTM（Loki、Grafana、Tempo、Mimir）**：生態最成熟，但要維運多個元件；官方比較表稱 Loki 處理高基數資料較弱。
- **Elasticsearch、OpenSearch**：全文檢索強，資源與維運成本較高。
- **SigNoz**：同樣是 OpenTelemetry 原生的全訊號平台，後端是 ClickHouse（未實測）。
- **Datadog、Splunk**：商業 SaaS，功能完整，費用高。

## 🛠️ 項目支援

- **安裝方式**：
  - 單機：官方 Docker 映像 `public.ecr.aws/zinclabs/openobserve`，或到下載頁取得執行檔。
  - 叢集：HA 模式用官方 Helm chart 部署到 Kubernetes。
  - 託管：OpenObserve Cloud。
- **文檔品質**：官方文件涵蓋 Quickstart、架構、HA 部署與 RBAC。README 有比較表與功能導覽，入門資訊充足；部分數字偏行銷且前後不一致。
- **社群活躍度**：
  - 上百名貢獻者，背後有商業公司支撐，持有 SOC 2 Type II 與 ISO 27001 認證。
  - 發版頻繁：最近一個月內有 v1.2.0 正式版，發布前經過三個 release candidate。
  - 主要支援管道是 Slack，另有 GitHub Discussions 與微信社群；開源版沒有 SLA。
- **授權條款**：開源版為 AGPL-3.0，可免費商用；修改後以網路服務形式提供給他人時，要公開修改內容。企業版使用商業授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 日誌、指標、追蹤、RUM、LLM 觀測與告警都有 |
| 易用性 | 4 | 單一執行檔幾分鐘可啟動；HA 部署與企業功能設定較複雜 |
| 文檔品質 | 4 | 文件結構完整；官方數字偏行銷，免費額度說法不一致 |
| 社群活躍度 | 4 | 發版頻繁、有公司支撐；生態不及 Grafana 與 Elastic |
| 長期前景 | 4 | 商業模式清楚；開源版缺權限控管，多人使用時常需要企業版 |

- **推薦指數**：推薦。評估 ELK 或 Grafana Stack 的替代方案時值得優先做 PoC。開源版沒有 RBAC 與 SSO；多人共用時，要把企業版的 50 GB/天免費上限與超出後的費用納入比較。
- **適合對象**：想降低日誌儲存成本的 SRE 與平台團隊、已採用 OpenTelemetry 的團隊，以及要監控 LLM 應用成本的產品團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/openobserve/openobserve)
- [README](https://github.com/openobserve/openobserve#readme)
- [官方網站](https://openobserve.ai)
- [官方文件](https://openobserve.ai/docs/)
- [下載頁與版本功能比較](https://openobserve.ai/downloads/)
- [定價頁](https://openobserve.ai/pricing/)
- [v1.2.0 release notes](https://github.com/openobserve/openobserve/releases/tag/v1.2.0)
- [HA 部署文件](https://openobserve.ai/docs/ha_deployment/)
- [Helm chart](https://github.com/openobserve/openobserve-helm-chart)
