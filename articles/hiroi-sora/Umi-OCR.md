---
title: Umi-OCR
summary: 免費開源的離線 OCR 軟體，支援截圖、批次圖片、PDF 文件與 QR Code 識別
discovered: 2026-09-04
repo: hiroi-sora/Umi-OCR
tags: [python, desktop, automation, stable, favorites]
rating: 推薦
source: 其他
---
# Umi-OCR

## 📌 項目簡介

Umi-OCR 是免費開源的離線 OCR 文字識別軟體，支援 Windows（Windows 7 x64 以上）與 Linux x64。它內建離線 OCR 引擎與多國語言識別庫，解壓即用，不需要網路，圖片不會上傳到雲端。除了截圖識別，也能批次處理大量圖片、識別 PDF 掃描檔、掃描與產生 QR Code，並提供命令列與 HTTP 介面給其他程式呼叫。

## ✨ 主要功能

- **核心特色**：
  - 截圖 OCR：快捷鍵截圖後立即識別，也可以貼上剪貼簿裡的圖片。
  - 批次 OCR：一次匯入數百張圖片，結果存成 txt、jsonl、md 或 csv。
  - 文件識別：支援 pdf、xps、epub、mobi、fb2、cbz，可輸出雙層可搜尋 PDF。
  - 忽略區域：框出浮水印或頁首頁尾的位置，識別時排除這些文字。
  - 排版解析：自動處理多欄、橫排與直排（由右至左）的閱讀順序。
  - 條碼：掃描 19 種格式的條碼與 QR Code，也能產生 QR Code。
- **技術亮點**：介面用 Qt（QML），邏輯用 Python。OCR 引擎以外掛方式提供，可在 PaddleOCR 與 RapidOCR 之間切換。介面支援繁體中文、英文、日文等語言。
- **使用方式**：下載壓縮檔解壓，執行 `Umi-OCR.exe`；依需要開啟截圖、批次或文件識別等分頁。

## 🎯 使用場景

- **適用情況**：
  - 從截圖、圖片或掃描檔擷取文字，又不想把資料傳到線上服務。
  - 大量掃描檔要轉成可搜尋的 PDF。
  - 在自己的腳本或程式裡呼叫本機 OCR。
- **目標用戶**：辦公室使用者、學生、翻譯工作者，以及需要本機 OCR 介面的開發者。
- **實際應用**：把講義或書頁掃描檔轉成文字；排除浮水印後批次識別漫畫或截圖；用 HTTP 介面串接自動化流程。

## ⚖️ 優劣分析

**優點**

- 完全免費、離線執行，隱私有保障。
- 免安裝，解壓即用；功能涵蓋截圖、批次、文件、條碼，一套解決。
- 引擎採用 PaddleOCR 與 RapidOCR，兩者都以中文印刷字為主要目標（推論；準確率未實測）。
- 命令列與 HTTP 介面方便整合進其他工具。

**限制**

- 不支援 macOS。
- 維護已放緩：最後的正式版是 2025-03 的 v2.1.5；之後只有 2025-05 的少量修正與翻譯更新，最後一次推送在 2025-11。作者沒有發布停止維護的公告，新回報的問題能否修正不確定。
- 內建引擎以印刷文字為主，手寫字與複雜表格的效果未實測。
- 圖形介面採 GPU 加速渲染，部分機器會出現截圖閃爍或介面錯位，要在設定裡切換渲染器。

**替代方案**

- **Windows 內建的 OCR（剪取工具的文字動作）**：系統內建、操作最少，功能較單純（未實測）。
- **PowerToys 的 Text Extractor**：Windows 上的截圖取字工具，使用系統 OCR 引擎（未實測）。
- **Tesseract**：老牌開源 OCR 引擎，以命令列為主，適合自行整合（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - GitHub Releases、SourceForge 或藍奏雲下載 `.7z` 壓縮檔或 `.7z.exe` 自解壓檔，解壓即用。
  - Windows 也可用 Scoop：`scoop bucket add extras` 後安裝 `extras/umi-ocr`（RapidOCR 引擎）或 `extras/umi-ocr-paddle`（PaddleOCR 引擎）。
  - Linux 版下載 `Umi-OCR_Linux_Paddle` 壓縮檔。
- **文檔品質**：README 以簡體中文為主，另有英文與日文版，各分頁的功能說明詳細。命令列與 HTTP 介面各有獨立手冊。
- **社群活躍度**：
  - 開發幾乎由作者一人負責；介面翻譯透過 Weblate 由社群協作。
  - issue 仍有使用者持續回報與討論，但近一年沒有新版本。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 截圖、批次、文件、條碼、命令列與 HTTP 介面都有 |
| 易用性 | 5 | 解壓即用，分頁式介面直觀 |
| 文檔品質 | 4 | README 與介面手冊詳細，以簡體中文為主 |
| 社群活躍度 | 2 | 2025-05 後沒有程式碼更新，只剩翻譯合併 |
| 長期前景 | 3 | 現有版本穩定可用，但後續維護不確定 |

- **推薦指數**：推薦。Windows 上免費離線 OCR 的頂尖選擇，現有版本功能完整、可以直接使用。維護停滯是唯一的大缺點，所以不列為必備。
- **適合對象**：需要離線、免費 OCR 的 Windows 或 Linux 使用者，特別是處理中日文內容的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/hiroi-sora/Umi-OCR)
- [README](https://github.com/hiroi-sora/Umi-OCR#readme)
- [v2.1.5 release notes](https://github.com/hiroi-sora/Umi-OCR/releases/tag/v2.1.5)
- [更新日誌（CHANGE_LOG.md）](https://github.com/hiroi-sora/Umi-OCR/blob/main/CHANGE_LOG.md)
- [命令列手冊](https://github.com/hiroi-sora/Umi-OCR/blob/main/docs/README_CLI.md)
- [HTTP 介面手冊](https://github.com/hiroi-sora/Umi-OCR/blob/main/docs/http/README.md)
- [OCR 引擎外掛](https://github.com/hiroi-sora/Umi-OCR_plugins)
- [Commit 紀錄](https://github.com/hiroi-sora/Umi-OCR/commits/main)
