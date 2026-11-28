---
title: PowerToys
summary: 微軟官方的 Windows 工具集，30 多種小工具涵蓋視窗管理、啟動器、取色與鍵盤重新對應
discovered: 2026-06-06
repo: microsoft/PowerToys
homepage: https://learn.microsoft.com/windows/powertoys/
tags: [csharp, dev-tools, desktop, stable, favorites]
rating: 必備
source: 其他
---
# PowerToys

## 📌 項目簡介

PowerToys 是微軟官方開發的開源工具集，把 30 多種 Windows 小工具包在同一個程式裡，補上系統原生功能的不足：視窗分區、快速啟動器、全域取色、螢幕文字辨識、鍵盤重新對應、批次改名等。每個工具可以單獨開關，只啟用需要的部分。由微軟團隊維護，免費且以 MIT 授權開源。

## ✨ 主要功能

- **核心特色**（節錄）：
  - **FancyZones**：自訂視窗分區，拖曳視窗時自動吸附到指定區域。
  - **Command Palette**：新一代啟動器（預設 `Win + Alt + Space`），可搜尋 App、檔案、設定、剪貼簿紀錄，並支援擴充套件；舊的 **PowerToys Run**（`Alt + Space`）仍保留。
  - **Color Picker**：全域取色器。
  - **Text Extractor**：擷取螢幕上任意區域的文字（OCR）。
  - **Always on Top**：讓任何視窗保持在最上層。
  - **Keyboard Manager**：重新對應按鍵與快速鍵。
  - **Peek**：選取檔案後快速預覽。
  - **PowerRename**、**Image Resizer**：批次改名、批次調整圖片尺寸。
  - **File Explorer Add-ons**：讓檔案總管預覽窗格支援 SVG、Markdown、原始碼、PDF 等格式。
  - 其他：Advanced Paste、Workspaces、Mouse Without Borders、Hosts 檔編輯器、環境變數編輯器、ZoomIt 等。
- **技術亮點**：以 C++ 與 C# 開發，各工具逐步改用 WinUI 3。安裝程式分為目前使用者與全機兩種，支援 x64 與 ARM64。可透過 `winget configure` 以 Desired State Configuration 描述設定。
- **使用方式**：安裝後在設定的首頁開關各工具、查看快速鍵；常駐系統匣執行。

## 🎯 使用場景

- **適用情況**：
  - 大螢幕或多螢幕，想把視窗排成固定版面。
  - 想用鍵盤快速開 App、找檔案、算數學。
  - 設計或開發時常要取色、量螢幕尺寸、擷取畫面文字。
  - 需要重新對應鍵盤（例如把 Caps Lock 改成 Ctrl）。
- **目標用戶**：所有想提升效率的 Windows 使用者，尤其是開發者、設計師與進階使用者。
- **實際應用**：用 FancyZones 把超寬螢幕切成三欄；用 Text Extractor 複製圖片裡的錯誤訊息；用 Hosts 檔編輯器切換測試環境。

## ⚖️ 優劣分析

**優點**

- 微軟官方維護，與 Windows 整合度高。
- 工具多且實用，各自可開關，不用的工具不會佔資源。
- 發版頻繁：2026 年正式版約每一到兩個月一版，期間另有修正版與 dev preview 預覽版。
- 完全免費、開源，安裝管道多。

**限制**

- 部分工具比專門軟體陽春，例如視窗管理不如 AquaSnap、啟動器的外掛生態不如 Flow Launcher（未實測）。
- 需要 Windows 10 2004（build 19041）以上或 Windows 11，只支援 64 位元（x64、ARM64）。
- 預設會收集基本診斷資料（遙測），可在設定與隱私文件中查看與調整。
- 工具多，第一次打開設定會覺得選項繁雜；建議只開需要的工具。
- 啟動器正在從 PowerToys Run 過渡到 Command Palette，兩者並存，選擇時容易混淆。

**替代方案**

- **Flow Launcher**：外掛更豐富的開源啟動器。
- **AquaSnap**：更進階的視窗吸附與排列工具（未實測）。
- **QuickLook**：與 Peek 類似的空白鍵預覽工具，支援格式與外掛較多。

## 🛠️ 項目支援

- **安裝方式**：
  - GitHub Releases：下載安裝程式，多數裝置選 x64 per-user。
  - Microsoft Store。
  - winget：`winget install Microsoft.PowerToys -s winget`；全機安裝加 `--scope machine`。
  - 社群維護的 Chocolatey（`choco install powertoys`）與 Scoop（`scoop install powertoys`，需先加入 extras bucket）。
  - 內建自動更新檢查。
- **文檔品質**：Microsoft Learn 上有完整文件，每個工具都有獨立頁面，說明設定、快速鍵與已知問題；repo 另有開發者文件。
- **社群活躍度**：
  - 數百名貢獻者，由微軟團隊審核合併；README 公開下一版的開發方向。
  - 貢獻程式碼多數需要簽署 Contributor License Agreement（CLA）。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 30 多種工具涵蓋日常大部分需求 |
| 易用性 | 4 | 各工具好上手；工具數量多，設定頁面選項繁雜 |
| 文檔品質 | 5 | Microsoft Learn 文件完整，每個工具都有說明 |
| 社群活躍度 | 5 | 官方維護、貢獻者多、發版頻繁 |
| 長期前景 | 5 | 微軟持續投入，持續新增工具並改用 WinUI 3 |

- **推薦指數**：必備。Windows 上同類首選，官方維護、免費開源，只開需要的工具也不增加負擔；個別工具不夠用時，再換成專門軟體。
- **適合對象**：所有 Windows 10、11 使用者，特別是開發者、設計師與經常多工操作的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/microsoft/PowerToys)
- [README](https://github.com/microsoft/PowerToys#readme)
- [官方文件](https://learn.microsoft.com/windows/powertoys/)
- [安裝說明與系統需求](https://learn.microsoft.com/windows/powertoys/install)
- [Command Palette 文件](https://learn.microsoft.com/windows/powertoys/command-palette/overview)
- [PowerToys Run 文件](https://learn.microsoft.com/windows/powertoys/run)
- [v0.102.3101 release notes](https://github.com/microsoft/PowerToys/releases/tag/v0.102.3101)
- [資料與隱私說明](https://aka.ms/powertoys-data-and-privacy-documentation)
