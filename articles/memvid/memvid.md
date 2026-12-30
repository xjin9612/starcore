---
title: Memvid
summary: 把資料、向量與全文索引打包成單一 .mv2 檔的 AI Agent 記憶層，不需要資料庫或伺服器
discovered: 2026-08-17
repo: memvid/memvid
homepage: https://www.memvid.com
tags: [rust, ai, database, beta]
rating: 觀望
source: 其他
---
# Memvid

## 📌 項目簡介

Memvid 是給 AI Agent 用的可攜式長期記憶層。一般 RAG 要分別架設向量資料庫、全文檢索與 metadata 儲存，Memvid 把內容、embedding、HNSW 向量索引、Tantivy 全文索引、時間索引與 WAL 全部放進一個 `.mv2` 檔。README 強調不會產生 `.wal`、`.lock`、`.shm` 之類的附屬檔。網路上流傳的「把資料編成 QR code 存進影片」是 v1 的做法，官方已宣告棄用；現行的 v2 是 Rust 實作的檔案格式，與影片無關。要注意的是，核心 repo 最後一次程式碼更新與發版都在 2026 年 5 月底，之後只有 README 修改。

## ✨ 主要功能

- **核心特色**：
  - 單檔記憶：複製 `.mv2` 檔就等於複製整個知識庫。
  - 混合檢索：BM25 全文檢索（Tantivy）與向量相似度（HNSW）可同時啟用。
  - Smart Frames：記憶以 append-only 的不可變單元依序寫入，每個單元帶時間戳記、checksum 與 metadata。
  - 時間回溯：可查詢過去某個時間點的記憶狀態，README 稱為 Time-Travel Debugging。
  - 多模態：CLIP 圖片 embedding、Whisper 音訊轉錄、PDF 文字抽取都是可選功能。
  - 加密：以密碼加密的 `.mv2e` 檔。
- **技術亮點**：
  - 核心 crate `memvid-core`，需要 Rust 1.85.0 以上；檔案格式規格公開在 `MV2_SPEC.md`。
  - Embedding 可用本機 ONNX 模型（BGE-small、BGE-base、Nomic、GTE-large），或 OpenAI API。
  - `set_vec_model()` 把索引綁定到特定模型；之後換模型查詢會直接回報 `ModelMismatch`，避免混用不同模型的向量。
  - `symspell_cleanup` 修復 PDF 抽出的斷字，例如把 `emp lo yee` 修回 `employee`。
- **使用方式**：提供 CLI、Node.js SDK、Python SDK 與 Rust crate 四種介面。Rust 端以 feature flag 開關功能，預設不含全文與向量檢索，要自行開啟 `lex`、`vec`。官方另有線上 sandbox 可以試用。

## 🎯 使用場景

- **適用情況**：
  - Agent 需要跨 session 的持久記憶，但不想為此維護一套向量資料庫。
  - 離線或內網環境，資料不能離開本機。
  - 知識庫要能像檔案一樣打包、傳送、放進版控。
  - 需要回頭查「Agent 當時知道什麼」的稽核情境。
- **目標用戶**：開發 AI Agent 的工程師，特別是單機、桌面應用與 CLI 工具這類不適合多開服務的情境。
- **實際應用**：把整份專案文件建成一個 `.mv2` 檔，隨應用程式一起發佈，讓內建的 Agent 離線檢索（依設計推論的用法，未實測）。

## ⚖️ 優劣分析

**優點**

- 不必部署任何服務，備份就是複製檔案。
- append-only 設計讓時間查詢與當機復原的實作比較單純。
- 索引與模型綁定的防呆設計務實，能擋下常見的向量混用錯誤。
- Apache-2.0 授權，商用限制少。

**限制**

- 開發明顯放緩：
  - 核心 repo 最後一個 release 是 2026 年 5 月底的 v2.0.140，修正 WAL 損毀與暫存目錄外洩。
  - 之後只有 README 修改，沒有程式碼提交。
  - 2026 年 10 月起社群陸續提出依賴套件安全公告的修正 PR 與 issue，至今沒有合併，也沒有維護者回應。
- README 的 benchmark 全是官方數字：LoCoMo 上 +35%、multi-hop +76%、P50 0.025ms、吞吐量 1,372 倍。README 說可重現，但沒有第三方驗證，導入前要自己測（未實測）。
- 單檔架構的取捨與 SQLite 類似：不適合多個行程同時寫入，也不能水平擴展（依架構推論）。
- v1 到 v2 是完全改寫，專案累積的關注度有一部分來自 v1 的 QR 影片做法，不能直接當成 v2 成熟度的指標（推論）。
- 本機 embedding 模型要手動用 `curl` 下載到 `~/.cache/memvid/text-models/`，不會自動抓取。
- 網路上 v1 與 v2 的資訊混雜，查資料時要先確認版本。

**替代方案**

- **LanceDB**：同樣是嵌入式、以檔案為主的向量資料庫，生態較成熟；沒有時間回溯的語意（未實測）。
- **sqlite-vec 加 SQLite FTS5**：最保守的組合，檢索邏輯自己組裝，可控性最高（未實測）。
- **Mem0、Zep**：專攻 Agent 記憶的抽取與摘要，通常要搭配向量庫或後端服務（未實測）。
- **Chroma**：上手快的向量資料庫，有嵌入式模式，但沒有單檔可攜的設計（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - CLI：`npm install -g memvid-cli`；Node.js：`@memvid/sdk`；Python：`memvid-sdk`；Rust：`cargo add memvid-core`。
  - repo 內另有 CLI 與 core 的 Docker 目錄。
- **文檔品質**：README 內容完整，涵蓋 feature flag、模型下載與檔案格式，另有 docs.memvid.com 與 `MV2_SPEC.md` 格式規格；外部網路上仍有大量過時的 v1 資訊。
- **社群活躍度**：
  - 二十多名貢獻者；有 Discord 社群，官方網站另有開發者與企業方案。
  - 2026 年 1 月到 5 月約一到數週發一版，之後停止發版。
  - open PR 從 2026 年 1 月起累積，多數沒有回應。
  - Python SDK 版本號已到 2.0.160，比核心 crate 的 2.0.140 新；SDK 是否另有維護節奏不確定。
- **授權條款**：Apache-2.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 全文、向量、時間索引、多模態與加密都在單一檔案裡 |
| 易用性 | 3 | SDK 齊全；feature flag 與手動下載模型有門檻 |
| 文檔品質 | 4 | README 與格式規格完整；外部 v1 資訊混亂 |
| 社群活躍度 | 2 | 2026 年 5 月後沒有程式碼更新，安全修正 PR 沒有回應 |
| 長期前景 | 2 | 概念獨特，但維護是否恢復不確定 |

- **推薦程度**：觀望。單檔記憶加時間回溯的組合少見，值得追蹤；但核心 repo 已半年沒有程式碼更新，依賴套件的安全公告也沒有處理。維護恢復、出現第三方 benchmark 之前，不建議用在正式環境。
- **適合對象**：做離線或單機 AI 應用、想研究嵌入式檢索與檔案格式設計的開發者；需要多節點寫入、高併發，或無法承擔維護停滯風險的團隊不適合。

## 🔗 參考來源

- [GitHub repo](https://github.com/memvid/memvid)
- [README](https://github.com/memvid/memvid#readme)
- [官方網站](https://www.memvid.com)
- [官方文件](https://docs.memvid.com)
- [v1 棄用說明](https://docs.memvid.com/memvid-v1-deprecation)
- [MV2 檔案格式規格](https://github.com/memvid/memvid/blob/main/MV2_SPEC.md)
- [v2.0.140 release notes](https://github.com/memvid/memvid/releases/tag/v2.0.140)
- [依賴套件安全公告 issue](https://github.com/memvid/memvid/issues/260)
- [memvid-core（crates.io）](https://crates.io/crates/memvid-core)
