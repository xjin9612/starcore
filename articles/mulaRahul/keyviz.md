---
title: Keyviz
summary: 即時在螢幕上顯示按鍵與滑鼠動作，適合錄教學影片與簡報
discovered: 2026-03-18
repo: mulaRahul/keyviz
homepage: https://keyviz.org
tags: [typescript, rust, desktop, beta]
rating: 推薦
source: 其他
---
# Keyviz

## 📌 項目簡介

Keyviz 是免費開源的按鍵視覺化工具，把正在按的鍵盤按鍵與滑鼠動作即時顯示在螢幕上。錄製教學影片、簡報或線上協作時，觀眾能看到你按了哪些快捷鍵。v1 用 Flutter 開發；v2.1.0 起作者從頭改寫，改用 Tauri（Rust 後端、TypeScript 與 React 前端），安裝檔縮小到約 4MB。

## ✨ 主要功能

- **核心特色**：
  - 顯示一般按鍵與組合鍵，也能顯示 Cmd + Click、Alt + Drag 這類鍵盤加滑鼠的組合。
  - 在游標旁顯示滑鼠點擊與滾輪動作，也可以整個關閉滑鼠事件。
  - 外觀可調：顏色（修飾鍵與一般鍵分開設定）、大小、版面、邊框、背景、位置與進出場動畫。
  - 篩選要顯示哪些鍵：只顯示快捷鍵，或逐鍵自訂。
  - 保留最近的輸入紀錄；記得多螢幕環境下選的顯示器。
  - 介面支援英文、中文、西班牙文與法文。
- **技術亮點**：Tauri 架構，Rust 負責擷取輸入，React 畫設定介面。樣式可匯出成 `.json` 備份。官網說明按鍵只在本機處理，不送上網路。
- **使用方式**：安裝後常駐系統匣，按鍵時畫面自動浮出按鍵圖示；在設定視窗調整樣式與篩選。

## 🎯 使用場景

- **適用情況**：
  - 錄製軟體操作教學，讓觀眾跟上快捷鍵。
  - 現場簡報或直播時展示操作過程。
- **目標用戶**：教學影片創作者、技術講師、直播主、做產品示範的開發者。
- **實際應用**：錄 IDE 或設計軟體的快捷鍵教學，搭配 OBS 錄影。

## ⚖️ 優劣分析

**優點**

- 免費版已涵蓋按鍵與滑鼠顯示、外觀自訂與篩選，一般教學錄影夠用。
- 改用 Tauri 後體積小；Windows 版已有程式碼簽章，不會跳出安全警告。
- 樣式細節多，畫面比多數同類工具精緻。

**限制**

- 正式支援只有 Windows 與 macOS。Linux 僅支援 X11，而且要自己從原始碼建置。
- 版本仍標為 beta（最新為 v2.1.2-beta）；改寫後的版本推出時間不長，偶有當機類的修正。
- macOS 版沒有經過 Apple 公證：首次開啟會顯示「已損毀」，要手動清除 quarantine 屬性。也要授予「輸入監控」與「輔助使用」權限。
- 部分樣式、動畫、滑鼠動畫與組合鍵說明文字屬於付費的 Keyviz Pro（一次性 9 美元）。
- 維護主要靠作者一人。

**替代方案**

- **Carnac**：Windows 上的開源按鍵顯示工具（未實測）。
- **KeyCastr**：macOS 上的開源按鍵顯示工具（未實測）。
- **OBS 的輸入顯示外掛**：只需要在錄影畫面顯示時可考慮（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Windows：從 GitHub Releases 下載 `.msi` 安裝。
  - macOS：下載 `.dmg`，移到 `/Applications` 後執行 `xattr -cr /Applications/keyviz.app`，再授予權限。
  - Linux（X11）：照 README 用 Node.js 與 Tauri 從原始碼建置。
- **文檔品質**：README 精簡，涵蓋功能、安裝、macOS 權限與建置步驟。沒有獨立的使用手冊，但設定介面直觀，需求不大。
- **社群活躍度**：
  - 作者為主要開發者，近期 release 都有少數外部貢獻者參與。
  - 2026 年發布 v2.1.0 到 v2.1.2，更新持續。
  - 接受 GitHub Sponsors 贊助，並以 Pro 版支持開發。
- **授權條款**：GPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 按鍵、滑鼠與自訂都齊全；部分樣式要付費 |
| 易用性 | 4 | 裝好就能用；macOS 要手動處理公證與權限 |
| 文檔品質 | 3 | README 夠入門，沒有詳細手冊 |
| 社群活躍度 | 3 | 更新持續，但以作者一人為主 |
| 長期前景 | 4 | 改寫後架構輕量，有 Pro 版收入支撐 |

- **推薦指數**：推薦。Windows 與 macOS 上錄教學影片的首選之一，免費版就夠用。Linux 使用者或需要穩定正式版的人要另外評估。
- **適合對象**：在 Windows 或 macOS 上錄製操作教學、做簡報示範的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/mulaRahul/keyviz)
- [README](https://github.com/mulaRahul/keyviz#readme)
- [官方網站](https://keyviz.org)
- [Keyviz Pro](https://keyviz.org/pro)
- [v2.1.0 release notes（改寫為 Rust／Tauri）](https://github.com/mulaRahul/keyviz/releases/tag/v2.1.0)
- [v2.1.2 release notes](https://github.com/mulaRahul/keyviz/releases/tag/v2.1.2)
- [macOS「已損毀」問題（issue 420）](https://github.com/mulaRahul/keyviz/issues/420)
