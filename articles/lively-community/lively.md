---
title: Lively Wallpaper
summary: 免費開源的 Windows 動態桌布工具，支援影片、網頁與 Unity／Godot 程式當桌布
discovered: 2026-06-19
repo: lively-community/lively
homepage: https://livelywallpaper.net
tags: [csharp, desktop, production]
rating: 推薦
source: 其他
---
# Lively Wallpaper

## 📌 項目簡介

Lively Wallpaper 是 Windows 的動態桌布工具，可以把影片、GIF、網頁，甚至 Unity 或 Godot 做的程式設成桌布，也能當螢幕保護程式。它完全免費、沒有付費功能，常被拿來當作 Wallpaper Engine 的免費替代品。全螢幕 App 或遊戲執行時會自動暫停桌布，降低資源佔用。repo 原本在作者 rocksdanister 的個人帳號下，現已移到 lively-community 組織。

## ✨ 主要功能

- **核心特色**：
  - 桌布類型：影片與 GIF、網頁（可互動）、Unity／Godot 程式；也支援 Shadertoy 網址。
  - 把媒體檔或網頁拖進視窗就能設成桌布；2.2 版起支援動態 WebP（匯入時轉成 WebM）。
  - 多螢幕：每個螢幕各自設定，或橫跨所有螢幕。
  - 任何桌布都能當螢幕保護程式。
- **技術亮點**：
  - 介面以 WinUI 3 與 Windows App SDK 開發；網頁桌布用 Chromium（CefSharp）渲染，影片用 mpv 或 VLC 硬體加速播放。
  - 提供 API 讓網頁桌布取得硬體讀數、音訊波形與播放中的音樂資訊，可做音樂視覺化或小工具。
  - 可用命令列控制，搭配 Python 或 AutoHotkey 自動化。
- **使用方式**：安裝後從內建桌布庫挑選，或拖入自己的檔案；在設定裡調整暫停規則。

## 🎯 使用場景

- **適用情況**：
  - 想要動態桌布，但不想購買 Wallpaper Engine。
  - 想用 HTML、CSS、JavaScript 自己做互動桌布或音樂視覺化。
  - 想用影片或網頁當螢幕保護程式。
- **目標用戶**：喜歡個人化桌面的一般使用者、遊戲玩家、會寫網頁的創作者。
- **實際應用**：多螢幕各放一段循環影片；用網頁桌布顯示 CPU 使用率與正在播放的歌曲。

## ⚖️ 優劣分析

**優點**

- 完全免費開源，沒有付費牆。
- 效能考量周到：全螢幕程式執行時暫停（約 0% CPU、GPU）；可依前景 App、使用電池或遠端桌面工作階段暫停。
- 2.2 版改用格狀覆蓋偵測，多個視窗並排蓋住螢幕時也能正確暫停。
- 支援的桌布類型多，網頁桌布可以做到高度互動。

**限制**

- 沒有像 Steam Workshop 那樣龐大的現成桌布庫，大多要自己找素材。
- 開發主要靠原作者一人，近期提交幾乎都出自同一位開發者，發版間隔長：v2.1 到 v2.2 隔了一年多，最新正式版是 2025 年 9 月的 v2.2.1.0。
- Wiki 文件標示仍在撰寫中（WIP）。
- Microsoft Store 版不能切換到 Beta 測試頻道；要嘗鮮得用安裝程式版。

**替代方案**

- **Wallpaper Engine**：Steam 上的付費軟體，有 Steam Workshop 大量社群桌布（未實測）。
- **ScreenPlay**：AGPL-3.0 授權的開源動態桌布工具（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Microsoft Store：需要 Windows 10 1809 以上。
  - 安裝程式：從 GitHub Releases 下載，需要 Windows 10 1903 以上。
  - winget：`winget install rocksdanister.LivelyWallpaper`（套件 ID 沿用作者舊帳號名稱）。
  - Store 版與安裝程式版的差異整理在 wiki。
- **文檔品質**：README 列出主要功能；wiki 有網頁桌布開發指南、API、命令列控制與效能設定說明，內容實用但標示未完成。
- **社群活躍度**：
  - 有 Reddit 與 GitHub Discussions；翻譯透過 Crowdin。
  - 主要由原作者開發，2026 年 9 月仍有提交（品牌更新、新增語言、設定調整）。
- **授權條款**：GPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 桌布類型多、暫停規則完整；缺少大型桌布庫 |
| 易用性 | 4 | 拖放即可設定；進階的網頁桌布要寫程式 |
| 文檔品質 | 3 | wiki 內容實用，但標示仍在撰寫中 |
| 社群活躍度 | 3 | 使用者多，但開發幾乎靠一人，發版間隔長 |
| 長期前景 | 3 | 已移到組織帳號，但維護人力集中在一人 |

- **推薦指數**：推薦。Windows 上免費動態桌布的首選之一，效能控制做得好；需要大量現成桌布時，付費的 Wallpaper Engine 仍有優勢。
- **適合對象**：想要動態桌布又不想付費的使用者，以及想用網頁技術做互動桌布的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/lively-community/lively)
- [README](https://github.com/lively-community/lively#readme)
- [官方網站](https://livelywallpaper.net)
- [v2.2.0.0 release notes](https://github.com/lively-community/lively/releases/tag/v2.2.0.0)
- [v2.2.1.0 release notes](https://github.com/lively-community/lively/releases/tag/v2.2.1.0)
- [Wiki](https://github.com/lively-community/lively/wiki)
- [Store 版與安裝程式版的差異（wiki）](https://github.com/lively-community/lively/wiki/Differences-Between-Distributions)
- [Microsoft Store 頁面](https://apps.microsoft.com/store/detail/9NTM2QC6QWS7)
