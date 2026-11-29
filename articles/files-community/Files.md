---
title: Files
summary: 社群打造的現代化 Windows 檔案管理器，有分頁、雙窗格、檔案標籤與 Git 整合
discovered: 2026-04-15
repo: files-community/Files
homepage: https://files.community
tags: [csharp, desktop, production]
rating: 推薦
source: 其他
---
# Files

## 📌 項目簡介

Files 是社群開發的 Windows 檔案管理器，目標是做出 Windows 上最好的檔案管理器。它採用 Fluent Design，與內建檔案總管並存，提供檔案總管沒有或較弱的功能：分頁、雙窗格、彩色檔案標籤、欄式檢視、Git 狀態顯示與命令面板。開發全程公開，功能方向依使用者回饋調整。

## ✨ 主要功能

- **核心特色**：
  - 分頁與雙窗格：同一個視窗開多個資料夾，左右兩欄之間直接拖放檔案。
  - 版面：詳細資料、清單、卡片、格狀、欄式（每層資料夾一欄，類似 macOS Finder）與自動選擇版面。
  - 檔案標籤：替檔案與資料夾加上彩色標籤，從側邊欄點標籤列出所有項目。
  - Git 整合：顯示變更的檔案與每個檔案最後一次 commit，從狀態列切換分支、pull、push。
  - 壓縮檔：智慧解壓縮，建立加密的 7z、ZIP 或分割的 7z。
  - 雲端硬碟：側邊欄顯示 OneDrive、Google Drive、iCloud、Dropbox 等 20 多種服務，前提是裝好各家的桌面同步程式。
  - 其他：命令面板、可自訂快速鍵與工具列、資料夾大小、FTP、檔案雜湊值、每個資料夾不同的背景圖。
- **技術亮點**：以 C# 與 WinUI 3（Windows App SDK）開發，目前目標框架是 .NET 10，最低支援 Windows 10 2004（build 19041）。
- **使用方式**：從 Microsoft Store 或官網的經典安裝程式安裝，與檔案總管同時存在；可在進階設定開啟實驗性的「設為預設檔案管理器」。

## 🎯 使用場景

- **適用情況**：
  - 常同時操作多個資料夾，想要分頁或雙窗格搬檔案。
  - 想用標籤整理散在不同資料夾的檔案。
  - 習慣 macOS Finder 的欄式檢視。
  - 開發者想在檔案管理器裡直接看到 Git 狀態。
- **目標用戶**：想要更現代介面的 Windows 使用者、從 macOS 轉來的使用者、需要分頁與雙窗格的進階使用者。
- **實際應用**：左窗格開下載資料夾、右窗格開專案資料夾，整理檔案時直接拖放。

## ⚖️ 優劣分析

**優點**

- 介面現代，與 Windows 11 風格一致。
- 分頁、雙窗格、標籤、欄式檢視一次到位，不必再裝其他外掛。
- 開發活躍：2026 年發了多個版本，最新正式版是 v4.3。
- 文件站整理了各功能與設定的說明。

**限制**

- 啟動速度與記憶體用量不如內建檔案總管。官方 FAQ 承認效能仍有改善空間，並說明開越多分頁、記憶體用量越高（未實測）。設定裡有「關閉視窗後留在背景執行」，可換取幾乎即時開啟。
- 右鍵選單是 Files 自己的，不支援檔案總管的完整右鍵選單；第三方右鍵擴充要對方配合才能整合。
- 「設為預設檔案管理器」是實驗功能，做法是攔截並轉送對檔案總管的呼叫，會修改登錄檔，官方建議先備份登錄檔。
- 安裝依賴 Windows Update 與傳遞最佳化服務；精簡版或用 debloat 腳本處理過的 Windows 不受官方支援。
- Microsoft Store 版需要付費購買；經典安裝程式免費，官方建議使用者改以 GitHub Sponsors 支持。

**替代方案**

- **Directory Opus**：付費，功能最完整的老牌檔案管理器之一（未實測）。
- **Total Commander**：共享軟體，經典雙窗格檔案管理器（未實測）。
- **One Commander**：同樣主打現代介面與欄式檢視（未實測）。
- **內建檔案總管**：Windows 11 已有分頁，若只需要分頁可以先不換。

## 🛠️ 項目支援

- **安裝方式**：
  - Microsoft Store：正式版（付費），另有可並存的 Files Preview。
  - 經典安裝程式：從官網下載頁取得。
  - winget：`winget install FilesCommunity.Files`。
  - 已安裝的版本會自動檢查更新，並在工具列顯示提示。
- **文檔品質**：文件站涵蓋功能、設定、疑難排解與從原始碼建置，內容完整且持續更新。README 本身很短，主要導向文件站。
- **社群活躍度**：
  - 數百名貢獻者，發版頻繁，2026 年 8 月一個月內就發了多個修正版。
  - 有 Discord 社群與 Crowdin 翻譯專案；README 指向公開的任務看板，方便新貢獻者找工作。
- **授權條款**：MIT 與 MPL-2.0 並存。repo 根目錄同時有 LICENSE-MIT 與 LICENSE-MPL（2026 年加入），多數既有檔案標 MIT，部分檔案標 MPL-2.0。單純使用不受影響；修改或再散布前要看各檔案的授權標頭。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 分頁、雙窗格、標籤、Git 都有；右鍵選單與預設檔案管理器仍有限制 |
| 易用性 | 4 | 操作與檔案總管相近，上手快；效能稍弱 |
| 文檔品質 | 4 | 文件站分類清楚，涵蓋功能與疑難排解 |
| 社群活躍度 | 5 | 貢獻者多、發版頻繁 |
| 長期前景 | 4 | 社群穩定；授權改為雙授權後的走向值得觀察 |

- **推薦程度**：推薦。想取代內建檔案總管、又要現代介面時，Files 是開源選項裡功能最齊的之一；要接受啟動與記憶體表現不如原生。
- **適合對象**：重視介面與多工操作，願意為此犧牲一些效能的 Windows 使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/files-community/Files)
- [README](https://github.com/files-community/Files#readme)
- [官方網站](https://files.community)
- [下載頁](https://files.community/download)
- [v4.3 release notes](https://github.com/files-community/Files/releases/tag/v4.3)
- [文件：雲端硬碟](https://files.community/docs/features/cloud-drives)
- [文件原始檔：FAQ](https://github.com/files-community/Website/blob/main/src/routes/docs/getting-started/faq/%2Bpage.md)
- [文件原始檔：疑難排解](https://github.com/files-community/Website/blob/main/src/routes/docs/getting-started/troubleshooting/%2Bpage.md)
- [文件原始檔：進階設定（預設檔案管理器）](https://github.com/files-community/Website/blob/main/src/routes/docs/customize-settings/advanced/%2Bpage.md)
- [LICENSE-MIT](https://github.com/files-community/Files/blob/main/LICENSE-MIT)
- [LICENSE-MPL](https://github.com/files-community/Files/blob/main/LICENSE-MPL)
