---
title: QuickLook
summary: 把 macOS 的「快速查看」帶到 Windows，選取檔案按空白鍵就能預覽
discovered: 2026-10-15
repo: QL-Win/QuickLook
homepage: https://quicklookapp.vercel.app/
tags: [csharp, desktop, stable, favorites]
rating: 推薦
source: 其他
---
# QuickLook

## 📌 項目簡介

QuickLook 把 macOS 的「快速查看」功能帶到 Windows：在檔案總管選取檔案後按空白鍵，立刻跳出預覽視窗，不必開啟對應的應用程式。再按一次空白鍵或 `Esc` 關閉，用方向鍵切換到上一個、下一個檔案。README 宣稱支援 100 多種格式，涵蓋圖片、影片、音訊、PDF、程式碼、壓縮檔與 3D 模型，不夠的格式再用外掛補。

## ✨ 主要功能

- **核心特色**：
  - 空白鍵預覽，`Enter` 直接開啟檔案，方向鍵切換檔案；可從預覽視窗直接拖出檔案。
  - 內建格式：常見圖片（含 PSD、RAW）、影片、音訊、PDF、Markdown、帶語法上色的程式碼與設定檔、ZIP／7Z／RAR 等壓縮檔內容、字型、3D 模型。
  - 除了檔案總管，也能在「開啟」「另存新檔」對話框與 Total Commander 等第三方檔案管理器中使用。
  - 外掛：OfficeViewer 不需安裝 Office 就能預覽 Word、Excel、PowerPoint；另有 CAD、PostScript、Jupyter Notebook、DuckDB 等社群外掛。
- **技術亮點**：以 C# 與 WPF 開發，目標框架是 .NET Framework 4.6.2；影片解碼使用 LAVFilters。外掛是 `.qlplugin` 檔，選取後按空白鍵即可安裝。
- **使用方式**：安裝後常駐系統匣，不需設定；選取檔案按空白鍵即可。

## 🎯 使用場景

- **適用情況**：
  - 在一堆照片、文件、影片裡找特定一個，不想逐一開啟。
  - 想快速看一眼壓縮檔或程式碼的內容。
  - 從 macOS 轉到 Windows，習慣用空白鍵預覽。
- **目標用戶**：常處理大量檔案的人，例如設計師、攝影師、開發者，以及從 macOS 轉來的使用者。
- **實際應用**：整理下載資料夾時用方向鍵逐一預覽，決定要留還是刪；在「開啟」對話框裡確認是哪一份文件再上傳。

## ⚖️ 優劣分析

**優點**

- 改變檔案瀏覽習慣的工具，裝了之後按空白鍵會變成反射動作。
- 內建格式多，外掛可再擴充。
- 有安裝程式、可攜版、Store、winget、Scoop 多種管道。
- 持續維護：2026 年發布 4.4.0 與 4.5.0，並有 nightly 版本。

**限制**

- Office、CAD 等格式要另外安裝外掛；部分舊外掛（例如 FontViewer、EpubViewer）已停止維護，wiki 改推薦其他外掛。
- Microsoft Store 版比其他版本晚 1 到 3 個工作天更新，而且不能在「開啟」「另存新檔」對話框中預覽。
- 4.5.0 更新 LAVFilters 後，release notes 提醒舊顯示卡或沒有最新 VC++ 執行階段的電腦可能無法播放影片。
- README 註明官方網站內容可能不準確或過時；網站由社群另一個 repo 維護。

**替代方案**

- **PowerToys Peek**：PowerToys 內建的快速預覽，若已裝 PowerToys 可以先試（未實測）。
- **Seer**：另一款 Windows 快速預覽工具（未實測）。
- **WinQuickLook**：Apache-2.0 授權的開源快速預覽工具（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - GitHub Releases：MSI 安裝程式（官方建議多數人使用）、EXE 安裝程式、可攜版 zip。
  - Microsoft Store：自動更新，但功能與更新速度如上所述有限制。
  - winget：`winget install QL-Win.QuickLook`。
  - Scoop：`scoop bucket add extras` 後 `scoop install quicklook`。
  - 外掛從各外掛的 GitHub Releases 下載 `.qlplugin` 檔安裝；移除時要先結束 QuickLook，再到資料目錄刪除資料夾。
- **文檔品質**：README 說明快速鍵、安裝方式與外掛安裝；wiki 整理各發行版差異與外掛清單。沒有完整的使用手冊，但工具本身很直覺。
- **社群活躍度**：
  - 數十名貢獻者，外掛生態由社群撐起。
  - 有中文 QQ 群與翻譯專案。
- **授權條款**：GPL-3.0；README 註明需要商業授權可聯絡團隊另行授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 內建格式多，外掛可擴充；部分格式要裝外掛 |
| 易用性 | 5 | 裝好就能用，只要記住空白鍵 |
| 文檔品質 | 3 | README 與 wiki 夠用，官網內容可能過時 |
| 社群活躍度 | 4 | 持續發版，外掛社群活躍 |
| 長期前景 | 4 | 長期維護中；PowerToys Peek 是官方的競爭者 |

- **推薦指數**：推薦。Windows 上最成熟的快速預覽工具之一，用過就回不去；Store 版有功能限制，建議改用 MSI 安裝程式。
- **適合對象**：每天要瀏覽大量檔案、想省下開啟應用程式時間的 Windows 使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/QL-Win/QuickLook)
- [README](https://github.com/QL-Win/QuickLook#readme)
- [官方網站](https://quicklookapp.vercel.app/)
- [4.5.0 release notes](https://github.com/QL-Win/QuickLook/releases/tag/4.5.0)
- [各發行版差異（wiki）](https://github.com/QL-Win/QuickLook/wiki/Differences-Between-Distributions)
- [外掛清單（wiki）](https://github.com/QL-Win/QuickLook/wiki/Available-Plugins)
- [OfficeViewer 外掛](https://github.com/QL-Win/QuickLook.Plugin.OfficeViewer)
- [Microsoft Store 頁面](https://www.microsoft.com/store/apps/9nv4bs3l1h4s)
