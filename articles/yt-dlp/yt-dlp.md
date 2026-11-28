---
title: yt-dlp
summary: 命令列影音下載工具，支援上千個網站，可選格式、抓字幕、轉檔與標記 SponsorBlock 片段
discovered: 2026-11-28
repo: yt-dlp/yt-dlp
tags: [python, cli-tools, automation, stable]
rating: 必備
source: 社群
---
# yt-dlp

## 📌 項目簡介

yt-dlp 是命令列的影音下載工具，從 YouTube 與上千個網站下載影片、音訊、字幕與縮圖。它是 youtube-dl 的分支，前身是已停止開發的 youtube-dlc。網站改版常讓下載失效，yt-dlp 靠頻繁發版跟上這些變動。除了命令列，它也能當 Python 函式庫嵌入其他程式。

## ✨ 主要功能

- **核心特色**：
  - 格式選擇與排序：指定解析度、編碼、檔案大小，自動合併最佳的影像與音訊。
  - 字幕、縮圖、章節與中繼資料：可下載並嵌入檔案。
  - 後處理：透過 ffmpeg 轉檔、抽出音訊、切分章節。
  - SponsorBlock 整合：標記或移除 YouTube 影片中的贊助片段。
  - `--cookies-from-browser`：從主流瀏覽器讀取 cookie，用來下載需要登入的內容。
  - 輸出範本：依頻道、播放清單、日期等欄位自訂檔名與資料夾。
  - 外掛系統：可另外安裝擷取器與後處理器。
- **技術亮點**：
  - 以 Python 撰寫，每個網站對應一個擷取器（extractor）。`supportedsites.md` 列出約 1,700 個擷取器，其中 100 多個標示為目前失效。
  - YouTube 需要解 JavaScript 挑戰：yt-dlp 用 `yt-dlp-ejs` 腳本搭配外部 JavaScript runtime 執行。
  - 發版分三個通道：`stable`、`nightly`、`master`。
- **使用方式**：`yt-dlp <網址>` 下載預設格式；常用參數如 `-x` 抽出音訊、`-f` 指定格式、`-o` 指定輸出範本。

## 🎯 使用場景

- **適用情況**：
  - 保存自己有權使用的影片或講座，供離線觀看。
  - 批次下載整個播放清單或頻道，並依規則命名與整理。
  - 抓取字幕與音訊，交給轉錄或翻譯工具處理。
  - 在腳本或服務中自動化下載流程。
- **目標用戶**：需要離線保存影音的一般使用者、研究人員、媒體與資料處理工作者、開發者。
- **實際應用**：先用 `-x` 下載講座音訊，再交給語音轉文字模型產生逐字稿；或用排程定期備份自己頻道的影片。

## ⚖️ 優劣分析

**優點**

- 支援的網站數量多，格式與後處理選項完整。
- 維護活躍，網站改版後通常很快有修正；2026 年已發布 13 個正式版。
- 提供多平台獨立執行檔，Windows 與 macOS 不需另外安裝 Python。
- 可嵌入 Python 程式，也有外掛系統，適合整合進自動化流程。

**限制**

- 外部相依：
  - ffmpeg 與 ffprobe：合併影像與音訊、後處理都需要，README 列為強烈建議。要裝的是 ffmpeg 執行檔，不是 PyPI 上同名的 Python 套件。
  - JavaScript runtime：完整支援 YouTube 需要 `yt-dlp-ejs` 加上一個 JavaScript runtime。官方 wiki 推薦 deno（預設啟用），也支援 Node.js、QuickJS；Bun 已列為不建議使用。官方的執行檔已內含 `yt-dlp-ejs`，runtime 仍要自己安裝。
- 更新頻率決定能不能用：README 說明 `stable` 版常跟不上網站變動，一般使用者建議改用 `nightly`；回報問題前也要求先更新到 `nightly`。舊於 90 天的版本會顯示更新提示。
- YouTube 的對策持續變動：近期版本仍在調整預設的 player client 與 PO Token 等機制，同一個指令過一段時間可能失效。
- 只有命令列介面，參數多，不熟命令列的人需要學習；圖形介面要找第三方前端。
- 版權與服務條款：
  - yt-dlp 不支援以侵權為主的網站，也不支援只提供 DRM 保護內容的服務（CONTRIBUTING 的新網站政策）。
  - YouTube 服務條款限制下載內容，除非取得授權或服務本身提供下載功能；也限制以自動化工具存取服務。
  - 上游 youtube-dl 在 2020 年曾因 DMCA 第 1201 條的通知被 GitHub 下架，同年 11 月 16 日恢復。
  - 下載是否合法依內容授權與所在地法律而定，本文不做法律判斷。

**替代方案**

- **youtube-dl**：yt-dlp 的上游。GitHub 上最後一個正式 release 是 2021.12.17，之後仍有 commit；新網站與 YouTube 的修正一般先出現在 yt-dlp（依兩邊 release 紀錄推論，未實測）。
- **gallery-dl**：專門下載圖片網站與相簿的命令列工具，GPL-2.0，與 yt-dlp 的定位互補（未實測）。
- **cobalt**：網頁介面的媒體下載服務，AGPL-3.0，可自架（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 獨立執行檔：Windows 下載 `yt-dlp.exe`，macOS 下載 `yt-dlp_macos`；Linux 可用需要 Python 的 `yt-dlp` 或獨立的 `yt-dlp_linux`。執行檔版本用 `yt-dlp -U` 更新。
  - pip：`python3 -m pip install -U "yt-dlp[default]"`；需要 Python 3.11 以上。
  - 套件管理器：winget、Scoop、Chocolatey、Homebrew、pacman 等。官方 wiki 提醒這些套件由第三方維護，版本可能落後。
  - 另外安裝 ffmpeg 與 deno 等 JavaScript runtime。
- **文檔品質**：README 涵蓋全部參數、輸出範本、格式選擇與嵌入範例，wiki 有安裝、FAQ 與 EJS 說明。內容完整，但篇幅長，新手不易找到重點。
- **社群活躍度**：
  - 上千名貢獻者，最近一個月內有正式版發布；有程式變更的日子就發布 nightly，11 月已發布十多個。
  - 有 Discord 社群；open issue 超過兩千個，反映支援網站多、回報量大。
- **授權條款**：程式碼是 Unlicense。PyInstaller 打包的執行檔含 GPLv3+ 的程式碼，整體依 GPLv3+ 授權；git repo 與 PyPI 套件只含 Unlicense 程式碼。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 網站支援、格式選擇、字幕與後處理都齊全 |
| 易用性 | 3 | 基本用法簡單；參數多，外部相依要自己裝 |
| 文檔品質 | 4 | README 與 wiki 完整；篇幅長，缺少入門導覽 |
| 社群活躍度 | 5 | 正式版與 nightly 發布頻繁，貢獻者多 |
| 長期前景 | 4 | 維護穩定；網站對策與法律風險是長期變數 |

- **推薦指數**：必備。命令列下載影音時，yt-dlp 是網站支援最廣、維護最積極的選擇。要記得定期更新、裝好 ffmpeg 與 JavaScript runtime，並自行確認內容授權。
- **適合對象**：需要離線保存或批次處理影音的使用者，以及要把下載流程寫進腳本的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/yt-dlp/yt-dlp)
- [README](https://github.com/yt-dlp/yt-dlp#readme)
- [支援網站清單](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)
- [CONTRIBUTING（新網站政策）](https://github.com/yt-dlp/yt-dlp/blob/master/CONTRIBUTING.md)
- [wiki：安裝](https://github.com/yt-dlp/yt-dlp/wiki/Installation)
- [wiki：EJS 與 JavaScript runtime](https://github.com/yt-dlp/yt-dlp/wiki/EJS)
- [2026.11.23 release notes](https://github.com/yt-dlp/yt-dlp/releases/tag/2026.11.23)
- [YouTube 服務條款](https://www.youtube.com/static?template=terms)
- [GitHub 部落格：youtube-dl 恢復上架](https://github.blog/news-insights/policy-news-and-insights/standing-up-for-developers-youtube-dl-is-back/)
- [youtube-dl](https://github.com/ytdl-org/youtube-dl)
- [gallery-dl](https://github.com/mikf/gallery-dl)
- [cobalt](https://github.com/imputnet/cobalt)
