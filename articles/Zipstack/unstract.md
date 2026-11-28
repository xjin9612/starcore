---
title: Unstract
summary: 用 LLM 把 PDF、掃描檔等非結構化文件轉成 JSON，並部署成 API 或 ETL Pipeline 的平台
discovered: 2026-10-28
repo: Zipstack/unstract
homepage: https://unstract.com
tags: [python, ai, data, self-hosted, beta]
rating: 推薦
source: 其他
---
# Unstract

## 📌 項目簡介

Unstract 是 Zipstack 開發的 LLM 文件抽取平台，處理發票、保單、病歷、KYC 文件這類版型多變的文件。使用者不必替每種版型寫 regex 或模板，而是用自然語言 prompt 描述要抽取的欄位，由 LLM 處理版型差異，輸出 JSON。它把「定義抽取規則、測試、上線」整條流程做成平台，結果可以透過 REST API 回傳，或由 ETL Pipeline 寫進資料倉儲。Unstract 有三種版本：AGPL-3.0 的開源版、官方託管的 Cloud 版，以及部署在自家 VPC 的 On-Prem 企業版；幾項提升準確度與降低成本的功能只在付費版。

## ✨ 主要功能

- **核心特色**：
  - Prompt Studio：用自然語言定義抽取 schema，上傳樣本文件驗證結果並調整 prompt。
  - API Deployment：上傳文件到 REST API，回傳結構化 JSON。
  - ETL Pipeline：從檔案來源批次取文件，處理後寫進資料庫或資料倉儲。
  - MCP Server 可接到 Claude 等 AI Agent；另有 n8n 節點。
- **技術亮點**：
  - 架構：React 前端、Django 後端、Celery worker、FastAPI platform service，底層是 Redis、RabbitMQ、PostgreSQL。
  - LLM 可接 OpenAI、Azure OpenAI、Anthropic、AWS Bedrock、Google Gemini、Mistral、Ollama 與 OpenAI 相容端點。
  - 向量資料庫：Qdrant、Pinecone、Weaviate、Milvus、PostgreSQL。
  - 文字抽取器：Zipstack 自家的 LLMWhisperer、Unstructured.io、LlamaIndex Parse。
  - 連接器來源有 S3、MinIO、GCS、Azure Blob、Google Drive、Dropbox、SFTP；目的地有 Snowflake、Redshift、BigQuery、PostgreSQL、MySQL、MariaDB、SQL Server、Oracle。
  - 支援 PDF、Office 與 ODF 文件、TXT、CSV、JSON 與常見圖片格式。
- **使用方式**：執行 `./run-platform.sh` 以 Docker Compose 啟動平台，設定 LLM、embedding、向量資料庫與文字抽取器，再到 Prompt Studio 撰寫抽取 prompt，最後部署成 API 或 ETL Pipeline。

## 🎯 使用場景

- **適用情況**：
  - 文件版型多、來源廠商多，規則式抽取難以維護。
  - 抽取結果要持續寫進資料倉儲做分析。
  - 想在內網自架，搭配本機模型（Ollama）處理敏感文件。
- **目標用戶**：金融、保險、醫療、稅務、KYC 領域的資料與後端團隊；要把文件處理包成內部服務的平台工程師。
- **實際應用**：
  - 抽取發票、收據、銀行對帳單的欄位後入帳。
  - 把保單與理賠文件轉成結構化資料。
  - 官方 cookbook 示範與 PostgreSQL 加 DeepSeek、Snowflake、BigQuery、n8n、CrewAI、PydanticAI 的整合。

## ⚖️ 優劣分析

**優點**

- 從 prompt 設計、測試到 API 或 ETL 上線一套完成，不只是 parser。
- LLM、向量資料庫與抽取器都可替換，開源版可以全部在本機跑。
- 雲端儲存與資料倉儲的連接器齊全。
- 開發活躍：2026 年 11 月單月就發了多個版本，背後有商業公司支撐。

**限制**

- 開源版缺少幾項付費功能，官方文件列出：
  - LLMChallenge：用兩個 LLM 交叉驗證，對不上就不回傳結果。
  - SinglePass 與 Summarized Extraction：降低 token 用量。
  - Human Quality Review：對照原文標示來源的人工審核介面。
  - SSO；README 另列企業 RBAC、SOC 2 等合規認證與附 SLA 的支援。
- 抽取品質依賴文字抽取器：
  - LLMWhisperer 是 Zipstack 的雲端服務，免費額度每天 100 頁，超過按頁計費。
  - 自架 LLMWhisperer 要買 On-Prem 企業方案。
  - 開源版也能改用 Unstructured 社群版等其他抽取器，品質差異未實測。
- 部署較重：多個服務加 Redis、RabbitMQ、PostgreSQL，README 要求至少 8 GB RAM，只列 Linux 與 macOS。
- 版本仍是 v0.x，發版頻繁，升級前要看 release notes。
- 預設值要處理：
  - 預設帳密是 `unstract`／`unstract`，要依文件修改。
  - 前端預設啟用 PostHog 使用分析，設定 `REACT_APP_ENABLE_POSTHOG=false` 可關閉。
  - `ENCRYPTION_KEY` 加密已存的 adapter 憑證，遺失後無法解密，必須備份。
- AGPL-3.0 加 CLA：修改後以網路服務對外提供時要公開修改內容；開源與付費版的功能邊界由公司決定。

**替代方案**

- **Unstructured**：偏文件解析與切塊前處理，不是完整的抽取平台（未實測）。
- **LlamaParse／LlamaExtract**：以雲端 API 為主，與 LlamaIndex 生態整合緊密（未實測）。
- **Docling**：IBM 開源的文件轉換函式庫，抽取與部署流程要自己組（未實測）。
- **MinerU、Marker**：專注 PDF 轉 Markdown 的品質，屬於上游 parser（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 需要 Linux 或 macOS、Docker 與 Docker Compose、Git、至少 8 GB RAM。
  - clone repo 後執行 `./run-platform.sh`，瀏覽 `http://frontend.unstract.localhost`。
  - 同一支腳本可指定版本（`-v`）、升級（`-u`）、本機建置映像（`-b`）、背景執行（`-d`）。
  - 不想自架可用官方 Cloud 版，有 14 天免費試用。
- **文檔品質**：官方文件涵蓋 Prompt Studio、API Deployment、ETL Pipeline、MCP Server、連接器清單與各版本說明，另有多篇整合 cookbook。
- **社群活躍度**：
  - 發版頻繁，release 分支與 backport 流程寫在 CONTRIBUTING。
  - PR 多數來自 Zipstack 團隊成員，有 Slack 社群與 `good first issue` 標籤。
- **授權條款**：AGPL-3.0；貢獻要簽 CLA（repo 有 CLA 檢查流程）。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 開源版可端到端運作；交叉驗證與人工審核在付費版 |
| 易用性 | 4 | 一支腳本啟動，Prompt Studio 對非工程人員友善 |
| 文檔品質 | 4 | 官方文件與 cookbook 豐富 |
| 社群活躍度 | 4 | 商業團隊主導，更新頻繁；外部貢獻者少 |
| 長期前景 | 4 | 有商業模式支撐；開源版的功能範圍由公司決定 |

- **推薦指數**：推薦。開源的 LLM 文件抽取方案裡，少數同時提供規則設計介面、API、ETL 與資料倉儲連接器的平台，值得 PoC。正式導入前要確認三件事：開源版缺少交叉驗證與人工審核是否可接受、文字抽取器用哪一套、AGPL 對產品的影響。
- **適合對象**：要在內網自架文件抽取服務的金融、保險、醫療資料團隊；想把文件抽取包成 API 或接進 Agent、n8n 的開發者。只需要 PDF 轉 Markdown 的輕量需求，Docling 或 Marker 更合適。

## 🔗 參考來源

- [GitHub repo](https://github.com/Zipstack/unstract)
- [README](https://github.com/Zipstack/unstract#readme)
- [官方網站](https://unstract.com)
- [官方文件](https://docs.unstract.com)
- [開源版說明（列出開源版沒有的功能）](https://docs.unstract.com/unstract/editions/open_source_edition/)
- [價格方案與 LLMWhisperer 免費額度](https://unstract.com/pricing/)
- [v0.204.0 release](https://github.com/Zipstack/unstract/releases/tag/v0.204.0)
- [CLA 檢查流程](https://github.com/Zipstack/unstract/blob/main/.github/workflows/cla.yaml)
