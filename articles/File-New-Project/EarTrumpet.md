---
title: EarTrumpet
summary: 取代 Windows 系統匣音量控制，每個 App 獨立調整音量，並可切換輸出裝置
discovered: 2026-05-01
repo: File-New-Project/EarTrumpet
homepage: https://eartrumpet.app
tags: [csharp, desktop, stable, favorites]
rating: 推薦
source: 其他
---
# EarTrumpet

## 📌 項目簡介

EarTrumpet 是 Windows 的音量控制工具，放在系統匣，取代內建的音量圖示。點開後列出每個正在發聲的 App，各自有音量滑桿，也能把 App 移到不同的播放裝置。Windows 本身有音量混合器，但入口藏在設定深處，平常不好用；EarTrumpet 把同樣的控制放到一鍵可達的位置，介面也跟隨 Windows 的淺色、深色模式與強調色。它得過 2022 年 Microsoft Store Community Choice Awards（Open Platform 類別）。

## ✨ 主要功能

- **核心特色**：
  - 每個 App 獨立調整音量與靜音；同一個 App 開多個工作階段時（例如多個瀏覽器分頁），可再展開個別調整。
  - 切換預設播放裝置，或把單一 App 的聲音導到指定裝置。
  - 多聲道的音量峰值顯示，以及獨立的完整混音器視窗。
  - 可設定快速鍵開啟面板、混音器或設定；滑鼠停在圖示上滾滾輪即可調音量（可關閉）。
  - 介面支援 20 多種語言，包含繁體中文。
- **技術亮點**：WPF 應用程式，透過 Windows Multimedia Device API 取得裝置與音訊工作階段。正式版跑在 .NET Framework；dev 分支已改為 .NET 8，尚未發布正式版。
- **使用方式**：安裝後常駐系統匣；點圖示開音量面板，右鍵選單切換預設裝置。

## 🎯 使用場景

- **適用情況**：
  - 開會時把聊天軟體的通知聲調小或靜音，保留會議聲音。
  - 玩遊戲時分別調整遊戲音效與語音通話音量。
  - 常在喇叭與耳機之間切換，或想讓某個 App 固定從特定裝置出聲。
- **目標用戶**：一般 Windows 使用者、遊戲玩家、經常線上開會的上班族。
- **實際應用**：音樂播放器走喇叭、會議軟體走耳機，兩邊音量各自調整。

## ⚖️ 優劣分析

**優點**

- 解決的痛點很具體，安裝後幾乎不必設定。
- 輕量，只常駐系統匣；外觀與 Windows 11 的設計一致。
- Microsoft Store、winget、Chocolatey 都能安裝，Store 版自動更新。
- 授權寬鬆，原始碼公開。

**限制**

- 功能刻意聚焦在音量與裝置切換，沒有等化器或音效處理。
- 正式版更新慢：最新正式版是 2.3.0.0（2023 年），之後的修正與新功能都還在 dev 分支，要嘗鮮得裝實驗性的 dev 版。
- GitHub Releases 頁面只有 2016 年的舊版本，最新版本要從 Store 或套件管理器取得，容易誤會專案停更。
- 當機時會透過 Bugsnag 回傳錯誤資訊，內容列在 PRIVACY.md；在意隱私的人要先看過。

**替代方案**

- **Windows 內建音量混合器**：不用安裝任何東西，但要進設定頁面才能逐一調整。
- **SoundSwitch**：專注在用快速鍵切換播放與錄音裝置，不做個別 App 音量（未實測）。
- **Volume²**：功能更多的音量控制工具，可自訂 OSD 與滑鼠手勢（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Microsoft Store（官方推薦）。
  - winget：`winget install File-New-Project.EarTrumpet`。
  - Chocolatey：`choco install eartrumpet`。
  - 想測試新功能可裝 dev 頻道，每次 dev 分支有提交就自動發布。
  - README 列出的支援系統是 Windows 10 1803 以上與 Windows 11；dev 版的變更紀錄寫明會停止支援部分已終止支援的 Windows 10 版本。
- **文檔品質**：README 精簡，另有技術說明、編譯說明、隱私說明與變更紀錄；一般使用者不太需要文件。
- **社群活躍度**：
  - 核心由少數維護者負責，翻譯交給 Crowdin 上的社群。
  - dev 分支 2025 年仍有功能提交（對數音量、混音器改進），2026 年以 CI 與翻譯更新為主。
  - 正式版發布間隔長，新功能進到 Store 的時間不確定。
- **授權條款**：MIT，但 LICENSE 開頭額外排除三個具名實體，不給予授權。GitHub 因此無法辨識為標準 MIT。一般個人與公司使用不受影響。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 個別音量、裝置切換、快速鍵齊全；刻意不做音效處理 |
| 易用性 | 5 | 裝好就能用，操作就是點開系統匣拖滑桿 |
| 文檔品質 | 3 | 文件不多，但工具本身幾乎不需要文件 |
| 社群活躍度 | 3 | 仍在維護，但正式版發布慢，主要靠少數維護者 |
| 長期前景 | 4 | 定位明確、口碑好；新版要等 dev 分支轉正式版 |

- **推薦指數**：推薦。在 Windows 上做個別 App 音量控制最順手的工具之一，裝了就會一直用；正式版更新節奏慢，是唯一要留意的地方。
- **適合對象**：常同時開多個會發聲的 App，想快速分開調整音量或切換裝置的 Windows 使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/File-New-Project/EarTrumpet)
- [README](https://github.com/File-New-Project/EarTrumpet#readme)
- [官方網站](https://eartrumpet.app)
- [Microsoft Store 頁面](https://www.microsoft.com/store/apps/9nblggh516xp)
- [變更紀錄（master，最新正式版 2.3.0.0）](https://github.com/File-New-Project/EarTrumpet/blob/master/CHANGELOG.md)
- [變更紀錄（dev 分支，尚未發布）](https://github.com/File-New-Project/EarTrumpet/blob/dev/CHANGELOG.md)
- [技術說明](https://github.com/File-New-Project/EarTrumpet/blob/master/EarTrumpet/README.md)
- [隱私說明](https://github.com/File-New-Project/EarTrumpet/blob/master/PRIVACY.md)
- [LICENSE](https://github.com/File-New-Project/EarTrumpet/blob/master/LICENSE)
