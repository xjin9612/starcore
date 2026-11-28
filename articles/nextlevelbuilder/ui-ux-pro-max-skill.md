---
title: UI UX Pro Max
summary: 給 AI 程式設計助手的 UI/UX 設計技能，依產品類型推薦風格、配色、字體並產生設計系統
discovered: 2026-03-30
repo: nextlevelbuilder/ui-ux-pro-max-skill
homepage: https://uupm.cc
tags: [python, agent-skills, ai, design, frontend]
rating: 可參考
source: 其他
---
# UI UX Pro Max

## 📌 項目簡介

UI UX Pro Max 是一個 AI 技能（skill），裝進 Claude Code、Cursor、Codex 等程式設計助手後，助手在做 UI 時會先查它的設計資料庫。它要解決 AI 產生的介面千篇一律、配色與排版缺乏章法的問題。它依產品類型（例如 SaaS、診所、美容 SPA）推薦版面模式、視覺風格、配色、字體組合，列出該避免的反模式與交付前檢查清單，再由助手照著實作。核心是一支 Python 搜尋腳本加上 CSV 資料集，不是生成模型本身。

## ✨ 主要功能

- **核心特色**：
  - 設計系統產生器：輸入產品描述，輸出版面模式、風格、配色、字體、互動效果、反模式與檢查清單。
  - 資料集：近 80 種 UI 風格、近 200 組依產業分類的配色、70 多組字體配對、20 多種圖表類型、140 多條 UX 準則。
  - 技術棧準則：涵蓋 React、Next.js、Vue、Svelte、SwiftUI、Flutter、Jetpack Compose、Tailwind、shadcn/ui 等 22 種技術棧；未指定時預設 HTML 加 Tailwind。
  - 可把設計系統存成 `design-system/<專案>/MASTER.md`，另可產生頁面覆寫檔、`preview.html` 預覽與 W3C Design Tokens 或 CSS 變數。
- **技術亮點**：搜尋以 BM25 排序，分成風格、配色、字體、版面、圖表、UX 等領域平行查詢，再套用依產業設定的規則。腳本只用 Python 標準函式庫，不連網、不安裝套件。新版會區分框架的新舊主版本，查詢舊版時只回傳標註為舊版的準則。
- **使用方式**：多數助手在你提出 UI 需求時自動啟用技能，直接說「幫我做 SaaS 的 landing page」即可；Kiro、Roo Code 等用 `/ui-ux-pro-max` 指令觸發。也可以自己執行 `search.py` 查詢。

## 🎯 使用場景

- **適用情況**：
  - 沒有設計師，想讓 AI 產生的介面有一致的設計語言。
  - 新專案起步，需要快速定下配色、字體與版面方向。
  - 想替既有 App 換主題，並保留元件結構與商業邏輯。
- **目標用戶**：用 AI 助手寫前端的獨立開發者、新創團隊、前端工程師。
- **實際應用**：讓 Claude Code 先產生並保存設計系統，之後每個頁面都依 `MASTER.md` 實作，維持跨 session 的風格一致。

## ⚖️ 優劣分析

**優點**

- 把散落的設計知識整理成助手查得到的結構化資料，產出比「直接叫 AI 做 UI」更有章法（依設計推論，效果未實測）。
- 支援的助手非常多，一套 CLI 可安裝到 20 多種工具。
- 不需 API 金鑰或網路，腳本只依賴 Python 3。
- 涵蓋無障礙與常見的實作陷阱，例如對比度、鍵盤焦點、`prefers-reduced-motion`、文字溢出。

**限制**

- 只提供設計準則，實際畫面品質仍取決於助手的實作能力，結果需要人工檢查。
- 推薦結果來自預先整理的規則與資料集，遇到複雜或品牌要求明確的設計時，能給的幫助有限。
- 開源版只涵蓋 UI/UX；品牌識別、Logo、簡報與素材生成屬於付費的 Premium 版。
- 正式 release 停在 2026 年 8 月的 v2.15.0，之後的更新只在 main 分支，用 CLI 安裝時要留意版本（依 release 紀錄推論）。
- 需要先安裝 Python 3。

**替代方案**

- **手動建立設計系統**：用 Figma 與 design tokens 自己定義，控制度最高，但要有設計能力。
- **shadcn/ui 等元件庫的預設主題**：直接沿用一套成熟的視覺語言，省去決策，但風格選擇較少。
- **Tailwind Plus（原 Tailwind UI）**：付費的現成版面與元件範本（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - CLI（官方建議）：`npm install -g ui-ux-pro-max-cli`，在專案中執行 `uipro init --ai claude`（或 `cursor`、`codex`、`all` 等）；加 `--global` 裝到使用者目錄。舊套件 `uipro-cli` 已停止更新。
  - Claude Code plugin marketplace：`/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill`，再 `/plugin install`。
  - GitHub CLI：`gh skill install nextlevelbuilder/ui-ux-pro-max-skill`。
  - 前置需求：Python 3。
- **文檔品質**：README 詳細說明安裝、各助手的啟用方式、進階指令與資料集，並提供多國語言版本。內容完整，但混雜 Premium 版與其他專案的宣傳。
- **社群活躍度**：上百名貢獻者，main 分支持續更新。GitHub 把主要語言標為 Python，因為資料與搜尋腳本是 Python；CLI 用 TypeScript 撰寫。
- **授權條款**：MIT（開源版）。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 風格、配色、字體、UX 準則與技術棧準則齊全；不含視覺素材 |
| 易用性 | 4 | 一行 CLI 安裝，之後自動啟用 |
| 文檔品質 | 3 | 說明詳細，但夾雜宣傳，重點分散 |
| 社群活躍度 | 4 | 貢獻者多、持續更新；正式 release 較少 |
| 長期前景 | 3 | 依賴 AI 助手的技能生態；開源版與付費版並存，功能分配由作者決定 |

- **推薦指數**：可參考。讓 AI 助手產生的介面更一致、更符合產業慣例，安裝成本低，值得在沒有設計師的專案試用。它提供的是準則而非保證，複雜設計仍需人工把關。
- **適合對象**：用 AI 助手開發前端、缺乏設計資源的獨立開發者與小團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
- [README](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill#readme)
- [官方網站](https://uupm.cc)
- [v2.15.0 release notes](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/releases/tag/v2.15.0)
- [風格資料集 styles.csv](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/main/src/ui-ux-pro-max/data/styles.csv)
