---
title: DeskBox
summary: 本地優先的 Windows 10/11 桌面整理工具，用真實資料夾支撐的格子收納檔案，另有待辦、剪貼簿與自訂小工具
discovered: 2026-09-12
repo: Tianyu199509/DeskBox
homepage: https://deskbox.fun
tags: [csharp, desktop, production]
rating: 推薦
source: 其他
---
# DeskBox

## 📌 項目簡介

DeskBox 是 Windows 10/11 的桌面整理工具，在原生桌面上加一層可自由擺放、可收合的「格子」（widget）。檔案格子由一般資料夾支撐，也能直接映射既有資料夾，不替換檔案總管，也不把檔案搬進自有資料庫。除了檔案收納，它還有待辦、隨記、剪貼簿歷史、全域搜尋、日期、天氣、音樂控制，以及可自己寫的自訂小工具。定位接近 Stardock Fences 的開源替代品，資料存在本機，不需要帳號。

## ✨ 主要功能

- **核心特色**：
  - 檔案格子：新建由資料夾支撐的收納格，或原地映射桌面與磁碟上的資料夾；搬進收納目錄時先複製、驗證後才提交，不自動刪除來源。
  - 疊放與格子組：資料夾可在格子內或 3×3、5×5 彈窗展開；任意格子可合併成分頁組，用 `Ctrl+Tab` 或滾輪切換。
  - 桌面整理工作台：依規則預覽要搬動的檔案，可開啟背景自動歸檔，並查看或復原整理紀錄。
  - 全域搜尋（`Alt+D`）：透過本機 IPC 讀取 Everything 的既有索引，與隨記、待辦、剪貼簿、應用程式、設定合併顯示；Everything 要另外安裝。
  - 剪貼簿歷史（`Alt+V`）：收文字、圖片、檔案，有離線 OCR 索引，敏感內容用 DPAPI 在本機加密。
  - 待辦、隨記、時光（日期、農曆、節氣）、天氣（MSN，失敗時改用 Open-Meteo）、音樂（Windows 媒體工作階段與同步歌詞）。
  - 膠囊模式：格子可收成膠囊，滑過展開；用 `F7`、雙擊 `Ctrl` 或自訂快捷鍵叫出全部格子。
- **技術亮點**：
  - C#、WinUI 3、Windows App SDK 2.7，以 .NET 10 Full Native AOT 發布；捷徑、縮圖等 Shell 操作走 Rust 原生層。
  - 自訂小工具用 `manifest.json` 宣告介面，原生渲染、不常駐 WebView；互動邏輯跑在 QuickJS 沙箱，有指令數、時間、記憶體上限，網路、檔案、執行命令等權限逐一授權。
  - Widget Studio 可用自備 API key 的 AI、外部 coding agent（`--mcp` stdio bridge）或網頁 AI 產生小工具，套用前要使用者確認；內建 14 個官方範本。
  - 依螢幕組合分別記住佈局，拔掉螢幕再接回會還原位置。
  - 設定視窗與 Widget Studio 跑在獨立的輔助行程，關窗即釋放記憶體；第三方 Shell 擴充異常不會拖垮主程式。
- **使用方式**：從 GitHub Releases 或官網下載 x64／ARM64 安裝檔，安裝後常駐系統匣，從托盤選單新增格子。

## 🎯 使用場景

- **適用情況**：
  - 桌面圖示長期堆積，又想維持「檔案就是一般檔案」，不想被整理工具綁住。
  - 想在桌面直接看到待辦、日期、天氣與播放控制，不想裝一堆小工具。
  - 多螢幕環境在不同地點切換，需要各自記住佈局。
- **目標用戶**：Windows 10/11 的重度桌面使用者；想找 Fences 開源替代品的人；對 WinUI 3 與 Native AOT 實務有興趣的 .NET 開發者。
- **實際應用**：把下載後散在桌面的檔案依規則歸入對應格子；搭配 Everything 與 QuickLook，在格子內按空白鍵預覽、用 `Alt+D` 找檔。

## ⚖️ 優劣分析

**優點**

- 定位克制：檔案仍在一般資料夾裡，解除安裝時收納目錄的檔案一律保留。
- 本地優先，不需要帳號；README 列出每一種連網行為（天氣、更新檢查、範本目錄、使用者設定的 AI 與 WebDAV 等）。
- 功能完成度高，發版頻繁，CHANGELOG 中英雙語且詳細。
- 介面有 13 種語言，含繁體中文。
- Native AOT 安裝檔內建執行階段，可離線安裝，不必另裝 .NET。

**限制**

- 只支援 Windows：需要 Windows 10 2004（build 19041）以上，Windows 11 建議 22H2 以上。
- GitHub 與官網的安裝檔沒有 Authenticode 簽章，只附 `.sha256`；開啟 Smart App Control 的 Windows 11 會擋下新版安裝檔。有簽章的是 Microsoft Store 版，官網說明它是「付費支持版本，功能與免費版相同」。
- 個人開發，外部 Pull Request 暫停受理，只收 Issues 與 Discussions，有單點維護風險。
- 授權正在往商業化調整：1.6.0 起改為 GPL-3.0-only 加商業授權的雙授權，作者保留在 1.7 之後加入閉源 open-core 模組、雲端同步或付費 AI 服務的權利。
- 搜尋依賴另外安裝的 Everything。
- 檔案操作曾出過嚴重問題：1.4.6 緊急修正格子間拖動 `.lnk` 會被誤刪進資源回收桶，1.4.9 重整拖放流程；之後版本仍持續修拖放與 Shell 相關問題。重度使用前建議先備份。

**替代方案**

- **Stardock Fences**：老牌桌面收納工具，付費、閉源（未實測）。
- **Microsoft PowerToys**：有視窗配置與啟動器等工具，但沒有桌面收納格子。
- **Rainmeter**：桌面小工具生態大、可高度客製，偏視覺主題，不做檔案收納（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - GitHub Releases 與官網提供 x64、ARM64 的 Inno Setup 安裝檔，內建私有 Windows App Runtime 2.7，可離線安裝；可裝在 `Program Files` 或不需要系統管理員權限的使用者目錄。
  - Microsoft Store 版是 Partner Center 簽章的 MSIX。
  - 從原始碼建置需要 Windows 11、.NET SDK 10.0.4xx、Rust 工具鏈與 Visual Studio C++ 建置工具。
- **文檔品質**：README 中英雙語，涵蓋功能、隱私與連網行為、系統需求、安裝與解除安裝、原始碼建置與專案結構；另有 CHANGELOG、簽章政策與授權說明。沒有獨立的使用者手冊。
- **社群活躍度**：
  - 由 Tianyu199509 一人維護，近兩個月內發了多個版本（1.6.0 與 1.6.2 相隔兩天）。
  - open issue 數量不少，社群參與以回報問題與翻譯為主。
- **授權條款**：
  - 1.6.0 起為 GPL-3.0-only 加商業授權；更早的 MIT 版本與 1.5.9 以前的 GPL 版本維持原授權。
  - 官方安裝檔個人與企業內部桌面使用免費，標準功能不按席位收費。
  - 以 GPL 散布修改版時，必須換掉 DeskBox 名稱與圖示，並移除指向 `deskbox.fun` 的更新與範本端點。
  - 獨立撰寫的 `.dbxwidget` 自訂小工具不受 GPL 傳染，可用任何授權發布。
  - 要併入閉源產品、OEM 預裝或轉售，需要向作者取得商業授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 檔案收納、整理規則、搜尋、剪貼簿、待辦與自訂小工具一次到位 |
| 易用性 | 4 | 安裝即用；設定項目多，未簽章的安裝檔會被 Windows 攔下 |
| 文檔品質 | 4 | README 雙語完整，連網行為交代清楚；缺使用者手冊 |
| 社群活躍度 | 3 | 發版頻繁，但單人維護、暫停受理 PR |
| 長期前景 | 3 | 開發投入大；單人專案，授權往 open-core 調整 |

- **推薦程度**：推薦。在開源的 Windows 桌面整理工具裡功能最完整，而且不綁住檔案，值得實際試用。要考慮的是單人維護、安裝檔未簽章，以及授權往商業化調整的走向，所以不到必備。
- **適合對象**：想整理 Windows 桌面、不想用付費閉源方案的個人使用者，以及需要多螢幕佈局記憶的人。需要跨平台、企業集中部署或把程式碼併入閉源產品時不適合。

## 🔗 參考來源

- [GitHub repo](https://github.com/Tianyu199509/DeskBox)
- [README](https://github.com/Tianyu199509/DeskBox#readme)
- [官方網站](https://deskbox.fun)
- [官網下載頁（Microsoft Store 版說明）](https://deskbox.fun/download/)
- [授權說明 LICENSING.md](https://github.com/Tianyu199509/DeskBox/blob/main/LICENSING.md)
- [簽章與完整性驗證政策](https://github.com/Tianyu199509/DeskBox/blob/main/docs/code-signing.md)
- [CHANGELOG](https://github.com/Tianyu199509/DeskBox/blob/main/CHANGELOG.md)
- [1.6.0 release notes](https://github.com/Tianyu199509/DeskBox/releases/tag/v1.6.0)
- [CONTRIBUTING](https://github.com/Tianyu199509/DeskBox/blob/main/CONTRIBUTING.md)
