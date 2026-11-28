---
title: OpenAPI Generator
summary: 依 OpenAPI 規格產生多種語言的 API 客戶端 SDK、伺服器 stub 與文件
discovered: 2026-03-02
repo: OpenAPITools/openapi-generator
homepage: https://openapi-generator.tech
tags: [multi-lang, api, dev-tools, stable, production]
rating: 必備
source: 其他
---
# OpenAPI Generator

## 📌 項目簡介

OpenAPI Generator 讀取 OpenAPI 規格檔，產生 API 客戶端 SDK、伺服器端 stub、API 文件與設定檔。支援四十多種程式語言，每種語言常有多個 HTTP 函式庫或框架可選。它在 2018 年從 Swagger Codegen fork 出來：Swagger Codegen 3.0.0 beta 發布後，四十多位主要貢獻者因方向分歧另起爐灶，改成社群主導。適合 API-First 開發：先寫規格，再由規格產生各端程式碼，讓前後端與 SDK 遵守同一份契約。

## ✨ 主要功能

- **核心特色**：
  - 客戶端：Java、Kotlin、Python、TypeScript、Go、Rust、Swift、C#、PHP、Ruby、Dart 等。以 TypeScript 為例，就有 Axios、Fetch、Angular、Node 等多種輸出。
  - 伺服器 stub：Spring、JAX-RS、ASP.NET Core、FastAPI、Flask、Gin、Echo、Ktor、Laravel、Rails 等。
  - 文件：HTML、Markdown、Asciidoc、PlantUML、Confluence Wiki。
  - 其他輸出：GraphQL schema、Protocol Buffer、MySQL schema、Postman Collection、JMeter 等。
  - 客戶端與伺服器生成器各有七、八十個。
- **技術亮點**：
  - 規格支援 2.0 與 3.0，3.1 是 beta 支援。
  - 輸出由 Mustache 模板產生，可覆寫模板或用設定檔調整套件名稱、命名規則與型別對應。
  - 每個生成器標示成熟度（stable、beta、experimental），文件站列出各自的選項。
- **使用方式**：

  ```bash
  openapi-generator generate -i petstore.yaml -g typescript-axios -o ./client
  ```

  也可以用 Maven、Gradle plugin 整合進建置流程，在 CI 每次重新產生。

## 🎯 使用場景

- **適用情況**：
  - 對外提供 API，需要同時維護多種語言的 SDK。
  - 微服務之間以 OpenAPI 規格定義介面，想讓呼叫端程式碼自動跟上規格變更。
  - 先寫規格再實作後端，用 server stub 產生介面與 DTO，只補商業邏輯。
- **目標用戶**：採用 API-First 流程的後端團隊、SDK 維護者、平台與基礎架構團隊。
- **實際應用**：前端專案在建置時依後端的規格產生 TypeScript client，型別隨規格更新；Spring 專案由規格產生 controller 介面。

## ⚖️ 優劣分析

**優點**

- 語言與框架涵蓋最廣，一套工具處理多種語言。
- 社群規模大，有核心團隊與技術委員會分語言維護，發版規律。
- 模板可完全客製，能配合團隊的程式風格。
- 產生的程式碼不受專案授權約束，歸使用者所有，可自由選擇授權。

**限制**

- 需要 Java 11 以上的執行環境；npm 與 pip 套件只是包裝，仍要 JVM。沒有 Java 時可改用 Docker。
- 各生成器品質不一：不少生成器標示 beta 或 experimental，產出的程式碼有時要調整模板或加後處理。
- 設定選項多，各生成器又有各自選項，要花時間摸索。
- 小版本也可能有破壞性變更（官方標註附 fallback），升級後要重新檢查產出。
- 規格來自不可信來源時有程式碼注入風險，README 明確提醒要先審查輸入。

**替代方案**

- **Swagger Codegen**：OpenAPI Generator 的前身，由 SmartBear 維護（未實測）。
- **各語言專用工具**：例如 TypeScript 的 openapi-typescript、Go 的 oapi-codegen、.NET 的 NSwag。只支援單一語言，產出通常更貼近該語言習慣（未實測）。
- **Kiota**：微軟的 OpenAPI 客戶端產生器（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Homebrew：`brew install openapi-generator`。
  - npm：`npm install @openapitools/openapi-generator-cli -g`，可用 `version-manager` 固定版本。
  - pip：`pip install openapi-generator-cli`；加裝 `jdk4py` extra 可免裝 Java（需要 Python 3.10 以上）。
  - Docker：`openapitools/openapi-generator-cli`；另有 `openapitools/openapi-generator-online` 網頁服務版。
  - 直接下載 Maven Central 上的 JAR，或用 Scoop、JBang。
  - 建置整合：Maven、Gradle plugin。
- **文檔品質**：文件站 openapi-generator.tech 有安裝、使用、客製化說明，並列出每個生成器的選項與功能支援表。GitHub wiki 有 FAQ。內容多，入門要先找到對的頁面。
- **社群活躍度**：
  - 上千名貢獻者，最近一個月內有正式版發布，大約每月一個小版本。
  - 有 Slack 頻道與 Open Collective 贊助；README 列出大量採用的公司與專案。
- **授權條款**：Apache-2.0。產生出的程式碼不受此授權約束。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 語言、框架與輸出類型涵蓋最廣 |
| 易用性 | 3 | 基本指令簡單；調整選項與模板要花時間，且需要 Java |
| 文檔品質 | 4 | 每個生成器都有選項文件；整體內容分散在文件站與 wiki |
| 社群活躍度 | 5 | 貢獻者多，每月發版 |
| 長期前景 | 5 | 社群主導、有企業贊助，是 OpenAPI 程式碼產生的主流工具 |

- **推薦指數**：必備。多語言 OpenAPI 程式碼產生的事實標準，需要從規格產生 client 或 server 時可以直接導入，中大型專案能省下大量重複工作。只用一種語言時，可以比較該語言的專用工具，產出可能更乾淨。
- **適合對象**：採用 API-First、要維護多語言 SDK，或想讓前後端共用同一份 API 契約的團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/OpenAPITools/openapi-generator)
- [README](https://github.com/OpenAPITools/openapi-generator#readme)
- [官方網站](https://openapi-generator.tech)
- [安裝說明](https://openapi-generator.tech/docs/installation)
- [生成器清單](https://openapi-generator.tech/docs/generators)
- [從 Swagger Codegen 遷移](https://github.com/OpenAPITools/openapi-generator/blob/master/docs/migration-from-swagger-codegen.md)
- [v7.28.0 release notes](https://github.com/OpenAPITools/openapi-generator/releases/tag/v7.28.0)
