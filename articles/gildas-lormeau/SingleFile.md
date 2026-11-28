---
title: SingleFile
summary: 把完整網頁存成單一 HTML 檔的瀏覽器擴充套件，另有命令列版本
discovered: 2026-09-06
repo: gildas-lormeau/SingleFile
homepage: https://www.getsinglefile.com
tags: [javascript, cli-tools, automation, stable, favorites]
rating: 必備
source: 其他
---
# SingleFile

## 📌 項目簡介

SingleFile 是瀏覽器擴充套件，把整個網頁連同 CSS、圖片、字型存成一個 HTML 檔。存下來的檔案用任何瀏覽器都能開，不需要安裝擴充套件，也不像 MHTML 只限特定瀏覽器。它支援 Chrome、Firefox（含 Android 版）、Edge、Safari（macOS 與 iOS）、Vivaldi、Brave、Opera 等瀏覽器。另有命令列版本 SingleFile CLI，用無頭瀏覽器批次存檔。作者 Gildas Lormeau 從 2010 年開始開發，至今仍頻繁更新。

## ✨ 主要功能

- **核心特色**：
  - 一鍵存下目前分頁，也能只存選取的內容或某個 frame。
  - 一次存多個分頁：選取的分頁、未釘選的分頁或全部分頁。
  - 自動存檔：開啟後，頁面每次載入完成就自動保存。
  - 存檔前標註：螢光筆、加註記、刪除不要的區塊。
  - 存到 Google Drive 或上傳到 GitHub；可以把頁面的 SHA256 寫上區塊鏈當作存在證明。
  - 輸出格式除了 HTML，還有自解壓 ZIP 等格式。
- **技術亮點**：
  - 存檔時移除沒用到的 HTML 與樣式並壓縮，檔案比直接內嵌所有資源小。
  - 處理全部在瀏覽器裡完成，不上傳到第三方伺服器。
  - 可以在存檔前後執行使用者腳本；CLI 透過 Chrome DevTools Protocol 或 WebDriver BiDi 控制瀏覽器。
- **使用方式**：點工具列的 SingleFile 按鈕或按 Ctrl+Shift+Y 存檔；右鍵選單有批次存檔、標註與自動存檔。

## 🎯 使用場景

- **適用情況**：
  - 保存可能被修改或下架的文章、文件與參考資料。
  - 離線閱讀，或把網頁存進筆記軟體、書籤管理工具。
  - 用 CLI 或 Docker 定期抓取網頁快照。
- **目標用戶**：研究人員、學生、資料收藏者、需要網頁快照的開發者。
- **實際應用**：Zotero Connector、ArchiveBox、Linkwarden、Karakeep 等工具都使用或相容 SingleFile 的輸出。

## ⚖️ 優劣分析

**優點**

- 單一 HTML 檔，任何瀏覽器都能開，好管理、好分享、可被搜尋索引。
- 版面還原度高，存的是瀏覽器實際渲染的結果。
- 主流瀏覽器都有官方商店版本，連手機版 Firefox 與 iOS Safari 都支援。
- 選項非常多，可依需求調整檔案大小、存檔速度與內容。
- 免費開源，維護者持續更新，發版頻繁。

**限制**

- 預設移除 JavaScript：摺疊標題、動態地圖、輪播這類互動元素在存檔裡無法運作。可以在選項關閉移除腳本，但不保證離線能用。
- 不適合專業典藏：官方 FAQ 明說，學術或專業網頁典藏應使用 WARC 格式的工具。
- 圖片多的頁面以 base64 內嵌，檔案會變大；自解壓 ZIP 格式可以改善。
- 瀏覽器禁止擴充套件在擴充商店等網域執行，這些頁面無法存檔。部分網站要額外開啟傳送 Referer 的選項才存得到圖片。
- 選項繁多，進階設定需要花時間摸索。

**替代方案**

- **瀏覽器內建的「另存網頁」或 MHTML**：不需安裝，但 MHTML 只有 Chromium 系瀏覽器能開。
- **ArchiveBox**：可自架的網頁典藏系統，支援 WARC 等多種格式，內部也能呼叫 SingleFile（未實測）。
- **WebScrapBook**：以擴充套件管理大量網頁收藏，有分類與搜尋（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 瀏覽器擴充套件：Chrome 線上應用程式商店、Firefox Add-ons、Edge 外掛程式、App Store（Safari）。
  - 手動安裝：下載 repo 的 zip 自行載入；Chrome 與 Edge 版本的原始碼在 SingleFile-MV3 repo。
  - SingleFile CLI：從 single-file-cli 的 Releases 下載執行檔，或用 Docker 映像 `capsulecode/singlefile`，或安裝 Deno 後執行。
- **文檔品質**：README 涵蓋安裝與主要操作，FAQ 與已知問題各有獨立文件。選項頁內建詳細說明，wiki 有隱藏選項與使用者腳本的說明。
- **社群活躍度**：
  - 維護者一人主導，數十名貢獻者參與；近期一週內就有多個版本發布。
  - 許多書籤、典藏與筆記工具整合 SingleFile。
- **授權條款**：AGPL-3.0；衍生自第三方的程式碼為 MIT。商業服務要使用時，作者提供另行授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 單頁、批次、自動存檔、標註、雲端上傳與 CLI 都有 |
| 易用性 | 5 | 一鍵存檔，預設值就能用 |
| 文檔品質 | 4 | FAQ 與已知問題完整；選項說明在擴充套件內 |
| 社群活躍度 | 4 | 更新非常頻繁，但開發集中在作者一人 |
| 長期前景 | 5 | 維護超過十五年，被眾多工具整合 |

- **推薦指數**：必備。把網頁存成單一檔案這件事，SingleFile 是同類首選：跨瀏覽器、還原度高、維護穩定。只有需要專業 WARC 典藏時才要找其他工具。
- **適合對象**：需要保存、離線閱讀或整理網頁資料的所有瀏覽器使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/gildas-lormeau/SingleFile)
- [README](https://github.com/gildas-lormeau/SingleFile#readme)
- [官方網站](https://www.getsinglefile.com)
- [FAQ](https://github.com/gildas-lormeau/SingleFile/blob/main/faq.md)
- [已知問題](https://github.com/gildas-lormeau/SingleFile/blob/main/known-issues.md)
- [SingleFile CLI](https://github.com/gildas-lormeau/single-file-cli)
- [v1.42.0 release](https://github.com/gildas-lormeau/SingleFile/releases/tag/v1.42.0)
