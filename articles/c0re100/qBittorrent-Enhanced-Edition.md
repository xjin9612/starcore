---
title: qBittorrent Enhanced Edition
summary: 非官方的 qBittorrent 強化分支，自動封鎖迅雷等只下載不上傳的客戶端
discovered: 2026-06-09
repo: c0re100/qBittorrent-Enhanced-Edition
tags: [cpp, desktop, self-hosted, stable]
rating: 推薦
source: 其他
---
# qBittorrent Enhanced Edition

## 📌 項目簡介

qBittorrent Enhanced Edition 是 c0re100 維護的 qBittorrent 非官方分支，不是 qBittorrent 官方團隊的產品。它在原版的基礎上加入自動封鎖功能，針對迅雷、QQ 旋風、百度網盤這類離線下載工具。這些客戶端常被批評只下載、不上傳，拖累公開種子的分享環境。除了封鎖功能，介面與操作和原版 qBittorrent 相同。

## ✨ 主要功能

- **核心特色**：
  - 自動封鎖迅雷、QQ、百度、Xfplay、DLBT 與離線下載器的 peer。
  - 選用功能：自動封鎖來自中國的不明 peer、封鎖 BitTorrent 媒體播放器的 peer，兩者預設關閉。
  - peer 白名單與黑名單。
  - 自動更新 tracker 清單，並擴充了 Web API。
- **技術亮點**：與原版相同，以 C++／Qt 開發，底層是 libtorrent。peer 的國家判斷用 DB-IP 的免費資料庫。封鎖機制不作用在私有種子上（NOTE.md 說明）。
- **使用方式**：安裝後與原版 qBittorrent 一樣操作，封鎖相關選項在設定裡切換。也有無圖形介面的 nox 版本，透過 WebUI 遠端管理。

## 🎯 使用場景

- **適用情況**：
  - 常下載公開種子，想減少「只拿不給」的 peer 佔用上傳頻寬。
  - 在 NAS 或伺服器上跑 nox 版，透過 WebUI 管理下載。
- **目標用戶**：重視分享環境的 BT 使用者、在 home lab 跑下載機的人。
- **實際應用**：在 Windows 桌面當日常 BT 客戶端；或在 Linux 主機跑靜態編譯的 nox 版。

## ⚖️ 優劣分析

**優點**

- 保留原版 qBittorrent 的功能與介面，沒有廣告，學習成本為零。
- 封鎖規則內建，不必自己維護 IP 黑名單或外掛腳本。
- 跟進官方版本快：原版 5.2.4 發布後約一週，就有對應的 5.2.4.10。
- 安裝管道多，Windows、macOS、主流 Linux 發行版都有套件。

**限制**

- 非官方分支，新的主要版本會晚到：原版 5.3.0 已在 2026-10 發布，本分支目前最新仍是 5.2.4.10。
- 不適合私有 tracker（PT）：作者在 NOTE.md 明確提醒，除非 PT 允許本客戶端，否則可能被封號。它對 tracker 回報不同的 User-Agent 與 PeerID，PT 可以辨識出來。
- 封鎖依據是客戶端識別字串與 IP，可能誤判，也可能被偽裝的客戶端繞過（推論）。
- 一般問題要回到 qBittorrent 官方的論壇與 wiki 查；只有強化功能的問題在本 repo 回報，支援管道分散。

**替代方案**

- **qBittorrent 原版**：官方維護、最新版本最早拿到；PT 使用者應選原版。
- **Transmission**：介面精簡、資源占用低，適合 NAS（未實測）。
- **Deluge**：以外掛擴充功能，可裝封鎖類外掛（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Windows：`winget install c0re100.qBittorrent-Enhanced-Edition`，或 Chocolatey、Scoop（extras bucket）、GitHub Release 的安裝檔。
  - macOS：`brew install c0re100-qbittorrent`，或 GitHub Release 的 universal dmg。
  - Linux：AppImage（x86_64、aarch64）、AUR、Ubuntu PPA、openSUSE 與 Debian 的 OBS 套件。
  - 無圖形介面：GitHub Release 提供多種架構的 nox 靜態編譯版。
- **文檔品質**：README 只列強化功能與安裝管道，NOTE.md 說明 PT 注意事項與多開方式。其餘操作直接沿用 qBittorrent 官方 wiki。強化功能本身的說明偏少。
- **社群活躍度**：
  - 持續跟進官方版本，2026 年已有多個正式版。
  - 多數 Linux 與套件管理器的套件由社群成員維護。
  - repo 的貢獻者名單包含上游 qBittorrent 的歷史，強化功能主要由維護者一人負責。
- **授權條款**：沿用 qBittorrent：原始碼為 GPL-2.0 或更新版本，二進位發行版為 GPL-3.0 或更新版本，另附 OpenSSL 例外條款。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 原版功能全保留，再加上自動封鎖與 tracker 清單更新 |
| 易用性 | 5 | 操作與原版相同，封鎖功能開箱即用 |
| 文檔品質 | 3 | 強化功能說明簡短，其餘仰賴官方 wiki |
| 社群活躍度 | 4 | 跟進官方穩定，但主要版本會晚到 |
| 長期前景 | 4 | 已維護多年；依賴維護者持續跟進上游 |

- **推薦指數**：推薦。下載公開種子時，它是原版 qBittorrent 之外最省事的選擇。PT 使用者與需要最新版本的人應選原版。
- **適合對象**：以公開種子為主、想減少吸血客戶端影響的 BT 使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/c0re100/qBittorrent-Enhanced-Edition)
- [README](https://github.com/c0re100/qBittorrent-Enhanced-Edition#readme)
- [NOTE.md（PT 注意事項）](https://github.com/c0re100/qBittorrent-Enhanced-Edition/blob/v5_2_x/NOTE.md)
- [release-5.2.4.10](https://github.com/c0re100/qBittorrent-Enhanced-Edition/releases/tag/release-5.2.4.10)
- [授權說明（COPYING）](https://github.com/c0re100/qBittorrent-Enhanced-Edition/blob/v5_2_x/COPYING)
- [上游 qBittorrent](https://github.com/qbittorrent/qBittorrent)
