---
title: Quarkdown
summary: 在 Markdown 裡加入函式與腳本的排版系統，一份原始碼可輸出論文、書籍、簡報與文件站
discovered: 2026-10-04
repo: iamgio/quarkdown
homepage: https://quarkdown.com
tags: [java, cli-tools, design]
rating: 推薦
source: 其他
---
# Quarkdown

## 📌 項目簡介

Quarkdown 是以 CommonMark 與 GFM 為基礎擴充的排版系統，用 Kotlin 寫成，跑在 JVM 上。它在 Markdown 裡加入函式呼叫（`.function {arg}` 語法），並具備圖靈完備的腳本能力：變數、條件、迴圈與自訂函式。純 Markdown 表達力不足，LaTeX 語法冗長又難學；Quarkdown 想用接近 Markdown 的門檻，同時涵蓋紙本與網頁輸出。

## ✨ 主要功能

- **核心特色**：
  - 一份原始碼、多種輸出，用 `.doctype` 切換文件類型：
    - `plain`：連續排版，適合靜態網站與筆記。
    - `paged`：分頁排版（paged.js），適合論文與書籍。
    - `slides`：互動簡報（reveal.js）。
    - `docs`：Wiki 與技術文件站。
  - 輸出格式：HTML、PDF、Markdown（GFM）與純文字。
  - 標準函式庫涵蓋版面、數學、條件、迴圈、圖表與 I/O；也能在 Markdown 裡定義函式，封裝成函式庫。
  - v2.7.0 加入套件管理：用 `.include {@atoms/名稱:版本}` 引入套件，`quarkdown create --template` 可從模板套件建立專案。
- **技術亮點**：
  - 即時預覽：`-p -w` 監看檔案並自動重新編譯；官方稱 100 多頁的官方 Wiki 約 2 秒編譯完。
  - 預設安全：權限系統限制文件存取系統資源。
  - 編輯器支援：官方 VS Code 擴充，社群維護的 IntelliJ IDEA 與 Vim 外掛，另有語言伺服器（LSP）模組。
  - repo 內附給 coding agent 用的 skill，讓 AI 助手寫出符合慣用法的語法。
  - v2.6.3 把 tokenizer 從 regex 改成 scanner，官方稱編譯第一階段最多快 5 倍。
- **使用方式**：`quarkdown create` 用互動精靈建立專案，`quarkdown c main.qd -p -w` 編譯並即時預覽，加 `--pdf` 輸出 PDF。`quarkdown repl` 可以互動試語法。

## 🎯 使用場景

- **適用情況**：
  - 同一份技術文件或書籍要同時產出 PDF 與網頁版。
  - 想用 Markdown 寫論文，又不想進入 LaTeX 生態。
  - 內容有大量重複結構（規格書、報告模板），想用函式抽出共用部分。
  - 以 docs as code 維護知識庫，用 CI 自動部署。
- **目標用戶**：技術寫作者、研究人員與學生、常做簡報的講者、想維護個人網站或 Wiki 的開發者。
- **實際應用**：作者的個人網站與 Quarkdown 官方 Wiki 都用它建置；GitHub Actions 可用 `setup-quarkdown` 自動編譯發布；一份講義可同時輸出分頁 PDF 與 reveal.js 簡報（推論，依文件類型功能判斷）。

## ⚖️ 優劣分析

**優點**

- 熟悉 Markdown 就能上手，學習曲線比 LaTeX 平緩。
- 輸出涵蓋紙本、簡報、靜態網站與文件站；官方比較表裡，LaTeX 與 Typst 都缺文件站輸出。
- 腳本能力強，重複內容能變成一行函式呼叫。
- 編譯快、即時預覽方便。
- 維護活躍：最近一個月內有 v2.8.0，2026 年 10、11 月各發一個次版本。

**限制**

- 非標準 Markdown：`.qd` 檔用自訂語法，GitHub 預覽、Obsidian 等一般 Markdown 工具無法正確顯示函式，換工具有轉換成本。
- 次版本也會有破壞性變更：例如 v2.8.0 移除 `.string` 函式，並改變引號參數的解讀方式；升級前要看 release notes。
- PDF 匯出需要 Chromium 系瀏覽器（例如 `chrome-headless-shell`），CI 映像會變大；官方安裝腳本會自動安裝。
- 套件生態剛起步：官方 `@atoms` 套件庫目前只有個位數的套件與模板，遠不及 LaTeX 與 Typst。
- 開發高度集中在作者 iamgio 一人，其他貢獻者的提交數量少，有 bus factor 風險。
- 數學公式、斷行斷頁等細節能否完全取代 LaTeX：不確定，要依文件類型實測。

**替代方案**

- **Typst**：現代排版系統，PDF 品質好；靜態網站輸出仍是實驗功能，沒有文件站輸出（依 Quarkdown 官方比較表）。
- **LaTeX**：學術排版標準，功能最完整，學習成本最高。
- **AsciiDoc**：技術文件導向，輸出多元，沒有腳本能力。
- **MDX**：Markdown 加 JSX，適合 React 文件站，紙本輸出要靠第三方工具。
- **Quarto**：以 Pandoc 為基礎，偏向資料科學與可重現報告；官方比較表沒有列入（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Linux、macOS：官方安裝腳本（會一併安裝 PDF 匯出用的瀏覽器）或 Homebrew；v2.7.0 起支援 Linux ARM。
  - Windows：PowerShell 安裝腳本或 Scoop。
  - CI：GitHub Actions 的 `quarkdown-labs/setup-quarkdown`。
  - 手動：下載 release 的 `quarkdown.zip`，或用 `gradlew installDist` 自行建置。
  - 官網另預告雲端編輯器 Quarkdown Studio，頁面仍以 waitlist 為主（未實測）。
- **文檔品質**：官方 Wiki 涵蓋快速入門、文件類型、CLI 選項與 PDF 匯出，另有標準函式庫的 API 文件。repo 內的 `mock` 文件展示所有視覺元素，可以直接編譯觀察。release notes 寫得詳細，每項變更附範例。
- **社群活躍度**：
  - 數十名貢獻者，但提交幾乎都來自作者本人。
  - open issue 少，發版頻繁。
  - 有 GitHub Sponsors 與企業贊助，登上 Trendshift 與 Product Hunt。
- **授權條款**：核心與多數模組為 GPL-3.0；CLI（`quarkdown-cli`）與語言伺服器（`quarkdown-lsp`）為 AGPL-3.0。用工具產生的文件通常不受影響；要修改或嵌入程式碼並對外提供時，要注意 copyleft 義務（非法律意見）。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 輸出目標涵蓋最廣，腳本與套件機制齊全 |
| 易用性 | 4 | 以 Markdown 為基礎，但函式語法仍要學 |
| 文檔品質 | 5 | Wiki、API 文件、mock 範例與詳細的 release notes |
| 社群活躍度 | 3 | 發版頻繁，但開發集中在單一作者 |
| 長期前景 | 4 | 套件生態剛起步，次版本仍有破壞性變更 |

- **推薦指數**：推薦。要讓一份內容同時輸出 PDF、簡報與網站時，它是目前涵蓋最完整的方案之一，值得在下一份技術文件或簡報試用。長期知識庫要先評估自訂語法的轉換成本、單一作者的維護風險與 GPL／AGPL 授權。
- **適合對象**：想用 Markdown 寫論文、書籍或簡報又要控制版面的人，以及要同時產出文件站與 PDF 的團隊。要把排版引擎嵌入閉源商業產品的人不適合。

## 🔗 參考來源

- [GitHub repo](https://github.com/iamgio/quarkdown)
- [README](https://github.com/iamgio/quarkdown#readme)
- [官方網站](https://quarkdown.com)
- [官方 Wiki](https://quarkdown.com/wiki)
- [v2.8.0 release notes](https://github.com/iamgio/quarkdown/releases/tag/v2.8.0)
- [v2.7.0 release notes（套件管理）](https://github.com/iamgio/quarkdown/releases/tag/v2.7.0)
- [v2.6.3 release notes（tokenizer 改寫）](https://github.com/iamgio/quarkdown/releases/tag/v2.6.3)
- [官方套件庫 @atoms](https://github.com/quarkdown-labs/atoms)
- [setup-quarkdown](https://github.com/quarkdown-labs/setup-quarkdown)
- [Quarkdown Studio](https://quarkdown.com/studio)
