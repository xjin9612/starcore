---
title: Flow Launcher
summary: Windows 鍵盤啟動器，搜尋 App、檔案與網頁，並有社群外掛商店可擴充
discovered: 2026-09-27
repo: Flow-Launcher/Flow.Launcher
homepage: https://flowlauncher.com
tags: [csharp, dev-tools, desktop, stable]
rating: 推薦
source: 其他
---
# Flow Launcher

## 📌 項目簡介

Flow Launcher 是 Windows 的鍵盤啟動器，定位類似 macOS 的 Spotlight 或 Alfred。按下熱鍵（預設 `Alt + Space`）叫出搜尋框，輸入幾個字就能開啟 App、找檔案、搜尋網頁、算數學或執行系統指令。它承襲 Wox 專案（LICENSE 保留 Wox 的著作權聲明），最大特色是社群外掛：內建外掛商店，在搜尋框輸入指令就能安裝。

## ✨ 主要功能

- **核心特色**：
  - 搜尋 App、檔案與檔案內容，可串接 Everything 或 Windows 索引。
  - 網頁搜尋與網址、瀏覽器書籤、計算機、Windows 與控制台設定搜尋。
  - 系統指令：關機、重新啟動、睡眠、鎖定、清空資源回收筒等。
  - Shell 指令：直接執行批次檔或 PowerShell 指令，可用系統管理員身分執行。
  - Dialog Jump：在「開啟」「另存新檔」對話框裡快速跳到搜尋到的路徑。
  - 預覽面板（`F1`）、拖放結果到其他視窗、遊戲模式（暫停熱鍵）、支援拼音搜尋。
- **技術亮點**：
  - 以 C# 與 WPF 開發，目前目標框架是 .NET 9。
  - 外掛可以用 C#、F#、Python 或 JavaScript／TypeScript 撰寫。
  - 主題可自訂，也能自己做主題。
- **使用方式**：安裝後按熱鍵輸入關鍵字；輸入 `pm install <外掛名稱>` 安裝外掛，或在設定的外掛商店瀏覽。

## 🎯 使用場景

- **適用情況**：
  - 想減少滑鼠操作，用鍵盤開 App、找檔案、搜尋網頁。
  - 需要比 Windows 開始功能表更快的檔案搜尋，搭配 Everything 使用。
  - 想把常用服務（Spotify、Steam、GitHub、Obsidian 等）整合進同一個搜尋框。
- **目標用戶**：重視鍵盤效率的使用者、開發者、從 macOS 轉到 Windows 的使用者。
- **實際應用**：輸入專案資料夾名稱直接開啟；輸入 `>` 執行指令；用外掛控制音樂播放。

## ⚖️ 優劣分析

**優點**

- 外掛生態豐富，有內建商店，安裝與更新都在搜尋框完成。
- 高度可自訂：熱鍵、主題、結果排序、各外掛的優先順序。
- 有可攜版，設定可以跟著資料夾走。
- 發版穩定，2026 年持續有 2.1.x 版更新。

**限制**

- 與 PowerToys Run 預設熱鍵都是 `Alt + Space`，兩者同時開會衝突，通常擇一使用。
- 外掛品質參差不齊，第三方外掛的維護狀況要自己判斷。
- 預設功能就夠用，但要發揮最大效益得花時間挑外掛、調設定。
- 安裝程式沒有程式碼簽章，第一次安裝時 Windows 可能跳出安全警告。
- 尚未上架 Microsoft Store；README 提醒只信任官方管道，小心仿冒網域。

**替代方案**

- **PowerToys Run／Command Palette**：PowerToys 內建的啟動器，設定較少；微軟已推出 Command Palette 作為 PowerToys Run 的下一代（未實測）。
- **Wox**：Flow Launcher 的前身，現在是跨平台啟動器（未實測）。
- **Listary**：以檔案搜尋與「開啟」對話框整合為主的閉源軟體（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - GitHub Releases 下載安裝程式或可攜版 zip。
  - winget：`winget install "Flow Launcher"`（ID 為 `Flow-Launcher.Flow-Launcher`）。
  - Scoop：`scoop install Flow-Launcher`；Chocolatey：`choco install Flow-Launcher`。
  - 需要 Windows 10 以上；想搶先試用可下載 early access 版本。
- **文檔品質**：README 完整列出功能、快速鍵與系統指令；官網另有使用技巧與外掛開發文件，涵蓋各種外掛語言。
- **社群活躍度**：
  - 上百名貢獻者，外掛作者社群活躍。
  - 有 Discord、Reddit 與 GitHub Discussions；翻譯透過 Crowdin。
  - 所有變更都走 PR，並以 milestone 標註預計發布的版本。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 內建功能齊全，外掛可擴充到幾乎任何服務 |
| 易用性 | 4 | 開箱即用；進階調整與挑外掛要花時間 |
| 文檔品質 | 4 | README 與官網文件完整，外掛開發也有說明 |
| 社群活躍度 | 5 | 貢獻者與外掛作者多，發版穩定 |
| 長期前景 | 4 | 社群穩定；同類有 PowerToys Command Palette 競爭 |

- **推薦指數**：推薦。Windows 上功能最完整的開源啟動器之一，外掛系統是最大賣點；只需要基本啟動功能時，PowerToys 內建的啟動器也夠用。
- **適合對象**：習慣用鍵盤操作、願意花時間打造自己工作流程的 Windows 使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/Flow-Launcher/Flow.Launcher)
- [README](https://github.com/Flow-Launcher/Flow.Launcher#readme)
- [官方網站](https://flowlauncher.com)
- [外掛清單](https://www.flowlauncher.com/plugins/)
- [v2.1.4 release notes](https://github.com/Flow-Launcher/Flow.Launcher/releases/tag/v2.1.4)
- [LICENSE](https://github.com/Flow-Launcher/Flow.Launcher/blob/dev/LICENSE)
- [PowerToys Run 文件（Command Palette 為其下一代）](https://learn.microsoft.com/windows/powertoys/run)
