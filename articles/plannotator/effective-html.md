---
title: Effective HTML
summary: 讓 AI agent 產出實用單檔 HTML 的 skill 集，涵蓋線框稿、互動原型、計畫與圖表
discovered: 2026-11-29
repo: plannotator/effective-html
homepage: https://www.effectivehtml.com
tags: [multi-lang, agent-skills, ai, design, beta]
rating: 可參考
source: 其他
---
# Effective HTML

## 📌 項目簡介

Effective HTML 是 Plannotator 團隊整理的 Agent Skill 集，教 AI agent 產出實用、自足的單檔 HTML：從低保真線框稿、可操作的原型，到計畫文件與系統圖。它的主張是「用 HTML 呈現你的意思」：HTML 幾乎能視覺化任何東西，常比一大段文字清楚。整個 repo 由 8 份 Markdown skill 組成，沒有程式或驗證器；README 建議先當參考資料讀，其次才是安裝成 skill。靈感來自 Thariq Shihipar 的文章〈The unreasonable effectiveness of HTML〉。

## ✨ 主要功能

- **核心特色**：
  - `html`：總入口，處理報告、說明頁、簡報、小工具等一般 HTML 需求，並把明確的請求轉給專門 skill。
  - `html-wireframe`：低保真線框稿，刻意保持未完成的樣子，讓審閱者專注在結構、資訊層級與流程；可並列兩到三種版面方向。
  - `html-prototype`：分成靜態 mockup 與可操作的 prototype 兩種模式，只做一條可信的流程與相關狀態。
  - `html-plan`：把既有計畫整理成好檢視的 HTML，保留原本的範圍、順序與承諾。
  - `html-diagram`：依要說明的關係選擇圖的形式（拓撲、時序、流程、狀態、階層等），也選擇用 HTML/CSS、SVG、Canvas 或 WebGL 呈現。
  - `design-artifact`：提供設計流程與創意方向，但不規定固定的視覺風格。
  - `big-pics-little-words`、`one-pager`：用大圖少字解釋主題或分享點子，這兩份複製自同團隊的 bro 專案。
- **技術亮點**：
  - 分層載入：`html` 負責分流，專門 skill 各管自己的保真度與行為，需要時才讀對應的 reference；每份 skill 也能單獨使用。
  - 刻意避免固定風格：skill 要求先找專案既有的設計系統（`AGENTS.md`、`CLAUDE.md`、design tokens），找不到才依主題自行決定，並寫明「標準是一致的用心，不是一致的外觀」。
  - 共同要求：輸出單一 HTML、CSS 與 JS 內嵌、不需建置；要有響應式與無障礙，並在瀏覽器中以寬窄兩種寬度檢查。
  - 附一個完整範例：同一份產品需求從三種線框稿方向走到可操作原型，附狀態清單與驗證紀錄。
- **使用方式**：裝好後直接請 agent 做 HTML，例如「把這份上線計畫做成 HTML」；`html` 會判斷要轉給哪個專門 skill。專門 skill 也能直接指名呼叫。

## 🎯 使用場景

- **適用情況**：
  - 產品討論初期，想用線框稿或原型代替長篇文字說明。
  - 把一份 Markdown 計畫或路線圖整理成方便團隊審閱的頁面。
  - 需要各種 HTML 產物，但不想每次都得到同一種 AI 風格。
- **目標用戶**：用 Claude Code、Codex 做產品探索的工程師、PM 與設計師，以及想撰寫自己 HTML skill 的人。
- **實際應用**：請 agent 先做三種版面方向的線框稿，選定後再用 `html-prototype` 做出一條可點擊的流程給利害關係人試用。

## ⚖️ 優劣分析

**優點**

- 範圍廣：一套 skill 涵蓋線框稿、原型、計畫、圖表與一般頁面。
- 輕量：全是 Markdown，沒有腳本與相依套件，內容短到幾分鐘就能讀完，也容易改成自己的版本。
- 尊重專案既有的設計語言，不強加固定風格。
- 角色分工清楚，例如線框稿刻意保持低保真、計畫不得改寫原本的承諾，可直接當寫 skill 的參考。
- MIT 授權。

**限制**

- 沒有任何自動驗證：版面、溢出與無障礙檢查都靠 agent 自己在瀏覽器檢查，品質取決於模型與 agent 能否操作瀏覽器（推論）。
- 圖表部分只有一份簡短原則，沒有類型範本或品牌設定。要風格一致的發表用圖，Diagram Design 更完整；要有驗證與互動探索的架構圖，Archify 更完整。
- 不固定風格也代表每次輸出的外觀不同，不適合要求跨文件一致的場合。
- 沒有版本號與 release，更新只能跟著 main 分支。
- README 同時推廣同團隊的 Plannotator（註解本機 HTML）與 tot（分享 HTML 連結），兩者都不是使用這些 skill 的必要條件。

**替代方案**

- **Diagram Design**：專注圖表，52 種類型、品牌化與嚴謹的 CI 檢查，風格固定為編輯風格。
- **Archify**：專注架構圖與一頁式解答，用 typed JSON 與驗證器確保輸出合法。
- **自己寫 prompt 或 skill**：需求單純時，直接在專案的 `CLAUDE.md` 寫幾條 HTML 產出規則也能達到類似效果（推論）。

## 🛠️ 項目支援

- **安裝方式**：
  - 全部安裝：`npx skills add plannotator/effective-html`；加 `--skill <名稱>` 可只裝單一 skill。
  - Claude Code 與 Codex 都有 plugin marketplace 指令。
  - 不安裝也能用：直接讓 agent 讀 repo 裡的 skill 檔。
- **文檔品質**：README 短而清楚，有簡中版；官方網站有分類型的指南、範例與參考資料。skill 本身就是文件，寫法具體。
- **社群活躍度**：
  - 少數貢獻者，主要由一位維護者撰寫。
  - 最近一次提交在 2026 年 10 月底；提交集中在 6 月與 8 月，之後明顯放緩。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 3 | 涵蓋面廣，但每種產物只有原則，沒有範本與驗證工具 |
| 易用性 | 5 | 一行安裝，或直接讀檔就能用 |
| 文檔品質 | 4 | skill 寫法具體，附完整範例與指南網站 |
| 社群活躍度 | 2 | 貢獻者少，提交頻率已放緩 |
| 長期前景 | 3 | 內容是 prompt，容易被模型與 host 的內建能力取代（推論） |

- **推薦指數**：可參考。想讓 agent 產出各種 HTML 產物、又不想被固定風格綁住時，是輕量的起點，也是寫 skill 的好範本；專做圖表時，Diagram Design 或 Archify 的完成度更高。
- **適合對象**：用 agent 做產品探索、常需要線框稿與原型的團隊，以及想參考如何拆分 skill 職責的 skill 作者。

## 🔗 參考來源

- [GitHub repo](https://github.com/plannotator/effective-html)
- [README](https://github.com/plannotator/effective-html#readme)
- [官方網站](https://www.effectivehtml.com)
- [Release readiness 範例](https://github.com/plannotator/effective-html/tree/main/examples/release-readiness)
- [html skill](https://github.com/plannotator/effective-html/blob/main/skills/html/SKILL.md)
- [HTML Wireframes and Prototypes for Coding Agents](https://docs.plannotator.ai/learn/code-context/html-wireframes-and-prototypes-for-coding-agents)
- [The unreasonable effectiveness of HTML](https://thariqs.github.io/html-effectiveness)
