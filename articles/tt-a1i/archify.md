---
title: Archify
summary: 讓 AI agent 把描述或程式碼倉庫畫成經過驗證、可互動的單檔 HTML 架構圖與一頁式解答
discovered: 2026-08-25
repo: tt-a1i/archify
homepage: https://archify.si
tags: [javascript, agent-skills, dev-tools, ai, design]
rating: 推薦
source: 其他
---
# Archify

## 📌 項目簡介

Archify 是一個 Agent Skill，不是傳統的繪圖工具。你在 Claude Code、Codex、Cursor、OpenCode 或 GitHub Copilot 裡描述一個系統，或請 agent 讀一個倉庫，agent 會先產生有型別的 JSON IR，經內建驗證器檢查後，渲染成一份自帶樣式與互動的 HTML。它要解決 AI 畫架構圖的兩個問題：圖不好看，以及圖裡有憑空推斷的關係。前者靠固定的視覺預設與版面規則，後者靠「互動只重用作者寫入的節點與關係，不推斷拓撲」的設計約束。後來的版本把範圍擴大到一頁式解答、程式碼結構診斷與 PR 說明。作者明說它不是通用繪圖編輯器，也不是 Mermaid 主題。

## ✨ 主要功能

- **核心特色**：
  - 10 種圖表類型：Architecture、Workflow、Sequence、Data Flow、Lifecycle，以及 3.1 版加入的 ERD、Class、Tree、Timeline、Waterfall，各有獨立 schema。
  - 一頁式解答（explainer）：結論在前，每個面板回答一個問題，可放表格、步驟、圖表與經驗證的圖；有四種樣式。
  - Architecture Diagnosis：讀倉庫找出相依循環、高耦合模組與複雜度熱點，連到對應原始碼；支援 JS/TS、Python、Java、Go、Rust、C/C++。
  - Architecture Delta：比對兩份已驗證的快照，列出新增、刪除、變更、移動與重接，不推論影響或風險。
  - 互動探索：搜尋與聚焦節點、追蹤上下游、探查兩點間路徑、比較角色；狀態可存成網址分享。
  - Story 模式與 PR 說明：可替圖加上導覽並匯出 1080p 影片；預設安裝的 `archify-pr` 會在準備 PR 時，對有實質變更的 diff 提議畫圖。
  - 匯出 PNG、SVG 與分享卡片。
- **技術亮點**：
  - 交付前原子驗證：schema、版面、HTML/SVG、線路與標籤淨空全部通過，才取代上一份合格的輸出。
  - 失敗時 `validate --json`、`deliver --json` 回傳穩定的規則碼與可用修正，讓 agent 只改局部。
  - 有原始碼佐證的節點標 `SRC n`，可展開釘選到某個公開 commit 的檔案與行號。
  - 附零相依的 Node CLI，可在對話外執行 `doctor`、`guide`、`validate`、`deliver`、`compare`。
  - 介面文字內建英文、簡中、繁中等 7 種語言。
- **使用方式**：安裝後在對話中說「用 Archify 畫：Browser → API → Redis 快取 → PostgreSQL」，再用「加上驗證」「凸顯 cache miss 路徑」逐步修改。要原始碼佐證時，在倉庫裡請 agent 分析後畫出執行時架構。

## 🎯 使用場景

- **適用情況**：
  - 技術文件或 onboarding 需要說清楚系統邊界與主要路徑。
  - PR 或設計評審要呈現架構變更前後的差異。
  - 想快速看出既有倉庫的相依循環與耦合熱點。
- **目標用戶**：已在用 agent CLI 的後端、架構、DevOps 工程師，技術寫作者，需要常常解釋系統的 tech lead。
- **實際應用**：官方示範追蹤 `mco-org/mco` 某個 commit，產出有原始碼佐證的執行時架構圖；部署評審可開啟 `deployment-ownership` 檢查，缺負責人或資料庫私有邊界時直接擋下。

## ⚖️ 優劣分析

**優點**

- 產出品質高，深淺主題與多套視覺預設開箱即用。
- 「不編造拓撲」寫進設計約束，比一般讓 LLM 自由畫圖可信。
- 輸出是單一 HTML，對方不用安裝 Archify 就能互動瀏覽。
- 驗證失敗有結構化回執，agent 能精準修正，不必整張重畫。
- 開發非常活躍：最近一週內有多次正式版。

**限制**

- 綁定 agent 工作流，沒有所見即所得編輯器；不熟 agent CLI 的人門檻偏高。
- 驗證器只保證結構與版面合法，不保證語意正確；release notes 也寫明自動檢查通過不代表不需要視覺審查。
- 明確不做 Mermaid 解析與託管分享。
- 預設會在回答需要結構時主動產生解答頁；不想要要在全域規則檔加 `[archify explainer: on-demand]`。
- 會每天約一次向官方網站查詢新版本並提示，不自動更新；設 `ARCHIFY_UPDATE_CHECK_DISABLED=1` 可關閉。
- 版本迭代快，3.0 曾移除舊的導覽檢視與分享卡；open issue 數量多。
- README 有大篇幅贊助商廣告，包含第三方 API 轉售服務；README 聲明第三方服務不代表 Archify。
- 在 Claude.ai 上傳 `archify.zip` 時，功能取決於沙箱有沒有 Node.js；Project Knowledge 只有以 prompt 驅動的簡化版。

**替代方案**

- **Diagram Design**：同樣輸出單檔 HTML，偏重編輯風格與品牌一致的靜態圖，類型更多，但沒有 typed IR 與互動探索。
- **Mermaid**：生態最大、GitHub 直接渲染，版面控制較弱。
- **Structurizr**：以 C4 模型描述架構，適合要嚴謹分層的團隊（未實測）。
- **D2、PlantUML**：文字定義的圖表語言，適合放進版控（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 用 `npx skills add` 從官方網站安裝，可指定 Cursor、Codex、Claude Code、OpenCode、Copilot；或請 agent 讀官方的 `llms.txt` 自行安裝。
  - 每個 release 附 `archify.zip`，可解壓到 skills 目錄或上傳到 Claude.ai；不需要 `npm install`，需要 Node.js 18 以上。
  - 另有 DeepSeek Harness 與 Hermes Agent 的社群整合。
- **文檔品質**：README 有英、簡中、日、韓四種語言，另有線上場景選圖指南、收錄實際案例與驗證回執的 Proof Lab、schema 參考、`SKILL.md` 契約、CHANGELOG 與 ROADMAP。
- **社群活躍度**：
  - 上百名貢獻者，作者是主要維護者。
  - 發版頻繁，正式版與 DSH 整合版分開發布。
  - 有 Discord、微信與 QQ 社群。
- **授權條款**：Apache-2.0，自 3.3.0 起由 MIT 改授權；之前以 MIT 授出的權利保留在 `LICENSE-MIT` 與 `NOTICE`。專案源自 Cocoon-AI/architecture-diagram-generator。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 10 種圖、一頁式解答、程式碼診斷、Delta 與影片匯出 |
| 易用性 | 3 | 對話式操作順暢，但前提是已有 agent 環境，且預設行為偏主動 |
| 文檔品質 | 5 | 多語 README、Proof Lab 與 schema 文件公開 |
| 社群活躍度 | 5 | 貢獻者多、發版頻繁 |
| 長期前景 | 4 | 投入大；範圍擴張快，行為與授權都還在變動 |

- **推薦指數**：推薦。要讓 agent 畫出可信、可互動的架構圖，它的驗證機制與原始碼佐證是同類少見的；升級前留意預設行為與授權的變更。
- **適合對象**：日常在 Claude Code、Codex 或 Cursor 工作、需要定期產出架構圖或解釋系統的工程師。尚未導入 agent 工作流，或需要多人協作編輯圖表的團隊，Mermaid 或 Excalidraw 更務實。

## 🔗 參考來源

- [GitHub repo](https://github.com/tt-a1i/archify)
- [README](https://github.com/tt-a1i/archify#readme)
- [官方網站](https://archify.si)
- [Proof Lab](https://archify.si/gallery.html)
- [CHANGELOG（3.3.0 授權變更）](https://github.com/tt-a1i/archify/blob/main/CHANGELOG.md)
- [v3.0.0 release notes](https://github.com/tt-a1i/archify/releases/tag/v3.0.0)
- [v3.3.2 release notes](https://github.com/tt-a1i/archify/releases/tag/v3.3.2)
- [NOTICE](https://github.com/tt-a1i/archify/blob/main/NOTICE)
