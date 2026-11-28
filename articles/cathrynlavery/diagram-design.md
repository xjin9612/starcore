---
title: Diagram Design
summary: AI agent 的編輯風格圖表技能，52 種圖表，輸出自足的 HTML + SVG，可套用自家品牌
discovered: 2026-08-13
repo: cathrynlavery/diagram-design
homepage: https://diagramdesign.dev
tags: [multi-lang, agent-skills, design, ai, dev-tools]
rating: 推薦
source: 其他
---
# Diagram Design

## 📌 項目簡介

Diagram Design 是一個 Agent Skill，讓 AI coding agent 畫出風格一致、可直接發表的圖表。它要解決的問題是：請 AI 畫圖，得到的常是圓角方塊加 Mermaid 風格的通用產物，和網站其他部分格格不入。作者 Cathryn Lavery 把一套編輯設計規範寫成 skill：一個強調色、1px 細線、無陰影、所有座標落在 4px 格線上。輸出是單一 HTML 檔，內嵌 SVG，雙擊就能離線開啟。它也能讀取你的網站萃取品牌色與字體，並把既有的 draw.io、Mermaid、Excalidraw、PlantUML 圖重繪成同一套風格。

## ✨ 主要功能

- **核心特色**：
  - 52 種圖表類型，每種有 minimal light、minimal dark、full-editorial 三種靜態變體。涵蓋架構、流程、時序、狀態機、ER、甘特、Sankey、魚骨圖、Wardley map、UML class、Git graph、等角爆炸圖等。
  - 品牌化 onboarding：對 agent 說「onboard diagram-design to 你的網址」，它萃取主色與字體，映射到 paper、ink、muted、accent 等語意 token，顯示差異後寫入。完成時附保真回執，列出取樣網址、色彩角色與字體來源。
  - 多客戶 profile：品牌存成具名 profile，專案根目錄放 `.diagram-design` 標記檔指定使用哪一個，不同專案互不干擾。
  - 匯入重繪：讀 draw.io（含內嵌在 `.drawio.png`、`.drawio.svg` 裡的壓縮資料）、Mermaid、Excalidraw 場景檔，以及 PlantUML 的時序圖與類別圖。
  - 匯入有四個旋鈕：格式、尺寸（文件、投影片、社群卡片、列印）、細節程度、受眾（工程師到主管，改的是措辭不是節點數）。每次匯入附一份保真帳本，列出合併、摺疊、丟棄了什麼。
  - 匯出 SVG 與 PNG；PNG 用 Playwright 渲染。
  - 無障礙預設開啟：SVG 帶 `role="img"`、標題與描述；可選的動畫遵守 `prefers-reduced-motion`。
- **技術亮點**：
  - Progressive disclosure：`SKILL.md` 只是索引，一般請求只多載入一個類型的 reference，類型再多也不會撐大 context。
  - 所有檔案引用語意 token（`accent`），不寫死色碼，改一處全部圖表跟著變。
  - CI 檢查嚴謹：原始碼 lint、headless Chromium 實際渲染檢查裁切與溢出、連接線與標籤的幾何檢查、Sankey 與 Treemap 等量化圖的數值守恆檢查、文件同步檢查。每個 PR 在 Linux、Windows、macOS 三個平台跑。
  - 已拍板的設計決策寫成 ADR 放在 `docs/adr/`。
  - 套件附 `self_check.py`，agent 可以檢查自己產出的圖。
- **使用方式**：安裝後用自然語言請 agent 畫圖，例如「畫我的 app 架構：前端、後端、資料庫、Redis 快取」。agent 會先說明選了哪種類型、尺寸與預計刪減，再輸出 `.html`。

## 🎯 使用場景

- **適用情況**：
  - 技術部落格、產品文件、提案簡報需要對外發表的圖。
  - 手上有一批 draw.io 或 Mermaid 舊圖，想統一翻新成同一套風格。
  - 顧問或外包同時服務多個客戶，各自需要不同品牌。
- **目標用戶**：用 AI coding agent 寫文章或文件、對配圖有要求的技術寫作者、架構師與 PM。
- **實際應用**：把一份 12 個節點的 draw.io 架構圖，以 `balanced` 細節、投影片尺寸、主管受眾重繪，放進季度簡報。

README 也明列不該用的情境：留在 Git 裡、每個 sprint 都會改的圖該用 Mermaid；清單與前後對照該用表格；只有一個方塊的圖直接寫成一句話。

## ⚖️ 優劣分析

**優點**

- 產出是自足 HTML，無建置步驟、預設無 JavaScript、離線可開；改用系統字型時完全不連網。
- 支援的 host 多：Claude Code、Codex、GitHub Copilot、Cursor、Factory Droid、Qoder、Pi、Kiro、OpenCode，以及任何讀取 Agent Skills 的工具。
- 匯入加保真帳本的設計，讓舊圖不必重畫，也看得出丟了什麼。
- CI 與驗收標準寫得具體，README 列出「這些不成立就是 bug」的條件。
- MIT 授權；圖示來自 Tabler Icons（MIT）與 Simple Icons（CC0）。PRIVACY.md 說明 skill 沒有伺服器與 telemetry。

**限制**

- 不是 diagram-as-code：輸出是完整 HTML，PR 裡沒有好讀的 diff。README 自己承認，常變動的文件圖仍以 Mermaid 為佳。
- 產出品質取決於使用的模型，同一個 prompt 兩次的版面可能不同（README 明載）。
- PNG 匯出要另裝 Playwright 與 Chromium；匯出只含圖本體，不含 full 變體的編輯卡片。
- 託管安裝下直接改 `style-guide.md` 會被更新覆蓋，要客製得走 profile 或 clone 後 symlink。
- 各 host 的更新方式不一致：Claude Code 要手動開啟第三方 marketplace 的自動更新，Pi 沒有自動更新，`npx skills` 安裝不跟隨 marketplace。
- Claude Desktop 的 skill 上傳限制 200 個檔案，要先用腳本打包精簡 ZIP。
- 預設字型從 Google Fonts 載入，開圖時會送出請求。
- 熱門 skill 容易出現冒名副本；README 說明官方版本只來自這個 repo。

**替代方案**

- **Mermaid**：純文字、GitHub 直接渲染、diff 清楚；視覺就是本專案要改善的部分。
- **Archify**：同樣輸出單檔 HTML，但走 typed JSON 加驗證器，偏重可互動探索的架構圖。
- **D2**：文字定義、主題與自動排版比 Mermaid 講究（未實測）。
- **draw.io、Excalidraw**：手動拖拉，自由度高但沒有一致的設計系統；兩者都能當本專案的匯入來源。

## 🛠️ 項目支援

- **安裝方式**：
  - 通用：`npx skills add cathrynlavery/diagram-design`。
  - Claude Code、Codex、Copilot、Factory Droid 各有 plugin marketplace 指令；marketplace 版才有匯入、匯出、profile 等 slash command。
  - 想直接改 style guide 時，clone repo 後把 `skills/diagram-design` symlink 到各 host 的 skills 目錄。
- **文檔品質**：README 詳盡，涵蓋各 host 安裝、不該用的情境與驗收標準。另有 `docs/cookbook.md`、`docs/adr/`、每個類型各自的 reference，以及線上畫廊。
- **社群活躍度**：
  - 數十名貢獻者，作者仍是主要維護者；最近一個月內持續有提交。
  - 不發 GitHub Release，版本號寫在 plugin manifest 與 CHANGELOG。
  - 有 CONTRIBUTING、CODE_OF_CONDUCT、SECURITY、PRIVACY 等治理文件。
- **授權條款**：MIT；`THIRD_PARTY_LICENSES.md` 交代圖示來源。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 52 種類型、品牌化、四種格式匯入、匯出都齊 |
| 易用性 | 4 | 一行安裝、自然語言操作；客製與更新路徑因 host 而異 |
| 文檔品質 | 5 | README、cookbook、ADR、畫廊與驗收標準俱全 |
| 社群活躍度 | 4 | 貢獻者多、提交頻繁；核心決策仍集中在作者 |
| 長期前景 | 4 | 工程投入扎實；依賴 agent host 與模型品質 |

- **推薦指數**：推薦。要讓 AI 產出可發表的圖，這是設計規範與驗證都最完整的 skill 之一；但輸出不能 diff，常改的文件圖仍適合 Mermaid，所以不列為必備。
- **適合對象**：用 AI coding agent 寫技術文章或文件、需要品牌一致配圖的個人與團隊，以及想參考 skill 架構與 CI 設計的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/cathrynlavery/diagram-design)
- [README](https://github.com/cathrynlavery/diagram-design#readme)
- [官方網站](https://diagramdesign.dev)
- [線上畫廊](https://cathrynlavery.github.io/diagram-design/)
- [CHANGELOG](https://github.com/cathrynlavery/diagram-design/blob/main/CHANGELOG.md)
- [CONTRIBUTING（CI 檢查說明）](https://github.com/cathrynlavery/diagram-design/blob/main/CONTRIBUTING.md)
- [PRIVACY](https://github.com/cathrynlavery/diagram-design/blob/main/PRIVACY.md)
