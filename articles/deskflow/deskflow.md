---
title: Deskflow
summary: 開源鍵鼠共享工具，一套鍵盤滑鼠跨電腦操作，含剪貼簿共享與 TLS 加密
discovered: 2026-12-12
repo: deskflow/deskflow
homepage: https://deskflow.org
tags: [cpp, desktop, dev-tools, production]
rating: 推薦
source: 社群
---
# Deskflow

## 📌 項目簡介

Deskflow 是開源的鍵盤滑鼠共享工具。桌上有兩三台電腦時，只用一組鍵盤滑鼠，游標移到螢幕邊緣就切到另一台。README 形容它是「不傳影像的軟體 KVM」：只傳輸入事件與剪貼簿，畫面仍由各台電腦自己的螢幕顯示。專案源自 Chris Schoeneman 在 2001 年建立的 Synergy。現在的 Synergy 是 Deskflow 下游的商業 fork，會贊助本專案並回饋程式碼。README 寫明 TLS 加密預設開啟，並支援 Wayland 與剪貼簿共享。

## ✨ 主要功能

- **核心特色**：
  - 鍵鼠共享：一台當 server（接實體鍵鼠），其他台當 client，游標跨過螢幕邊緣就切換控制對象。
  - 剪貼簿共享：README 稱它是核心功能；v1.27.0 修正了 macOS 圖片複製貼上，並加入 Wayland 的剪貼簿支援。
  - TLS 預設開啟，連線時以憑證指紋確認對方身分。
  - 跨平台：Windows、macOS、Linux 與 FreeBSD 可以混搭，例如 Windows 桌機控制 Mac 筆電。
  - 網路相容：與 Input Leap、Barrier 的 server 或 client 直接互通；Deskflow client 也能連 Synergy 1 server。
  - v1.27.0 新增的功能包括：進出某台電腦時執行指令、IPv6 與 link-local 連線、Wayland 的全域快捷鍵（portal GlobalShortcuts）。
- **技術亮點**：
  - 以 C++ 與 Qt 6 撰寫，用 CMake 建置。
  - Wayland 支援透過 `libei` 與 `libportal`。`libei` 的作者 Peter Hutterer 也是 Deskflow Wayland 實作的作者。
  - CI 除了各平台建置，還有 CodeQL、SonarCloud 與 valgrind 分析。
  - 有公開的漏洞通報流程：先修在 master、發 continuous build，再公開 advisory。2026-12-12 時 repo 共公開 13 則 security advisory，其中 7 則在 2026 年發布。
- **使用方式**：在每台電腦安裝 Deskflow。一台設為 server，在 GUI 拖拉排好各台螢幕的相對位置；其他台設為 client，填入 server 位址並確認 TLS 指紋即可。

## 🎯 使用場景

- **適用情況**：
  - 桌上同時有工作機與個人機、桌機與筆電，不想切換多組鍵鼠。
  - 跨作業系統開發與測試，例如主力在 Linux，另一台 Mac 跑 iOS 模擬器。
  - 已在用 Barrier 或 Input Leap，想換到仍在維護的專案。
- **目標用戶**：多台電腦並用的開發者、設計師、IT 人員與一般桌面使用者。
- **實際應用**：Windows 桌機接實體鍵鼠當 server，旁邊的 MacBook 當 client；滑鼠移過右邊螢幕邊緣就操作 Mac，Windows 上複製的文字可以直接在 Mac 貼上。

它不適合的情境：需要看到遠端畫面時（應改用遠端桌面或硬體 KVM），以及電腦不在同一個網路、要跨網際網路連線時。後者 README 沒有寫，是依「控制附近的電腦」的定位推論。

## ⚖️ 優劣分析

**優點**

- 免費開源，功能沒有付費牆；同源的 Synergy 是付費產品。
- 平台覆蓋廣：Windows x64 與 arm64、macOS Apple Silicon 與 Intel、多個 Linux 發行版與 FreeBSD。
- 和 Barrier、Input Leap 網路相容，可以逐台換裝，不必一次全換。
- 有商業下游贊助，主要維護者持續提交，長期維護的可信度比純志工專案高（這是推論）。
- 漏洞通報與公開流程寫在 `docs/Security.md`，近一年持續修補並公開 advisory。

**限制**

- Wayland 仍有已知問題，README 寫部分功能「可能無法使用或損壞」，並另開討論串列出問題清單。
- 原生 Linux 套件要求 libei 1.3+、libportal 0.8+、Qt 6.7+；較舊的發行版只能改用 Flatpak。
- macOS 要手動授予輔助使用權限，Sequoia 還要允許區域網路存取；升級時要先把舊項目從清單移除，才能重新授權。
- macOS 簽章的說法不一致：README 寫未經 Apple 公證、要執行 `xattr -c` 才能開啟；但 CI 在 tag 建置時會對 dmg 簽章、notarize 並 staple。v1.27.0 的 dmg 是否已公證，本文沒有實際驗證，不確定。
- macOS 最低版本也有出入：README 寫 Apple Silicon 版需要 macOS 13，CI 的 arm64 deployment target 卻設為 14。實際最低版本不確定。
- Windows 安裝檔：在 CI 與 `deploy/windows` 設定裡找不到程式碼簽章步驟，安裝時可能出現 SmartScreen 警告（推論，未實測）。Windows 還要另裝 Microsoft Visual C++ Redistributable。
- 2026 年公開的 advisory 包括未驗證 IPC 的本機提權與多個越界讀取；README 也寫只有最新 minor 版本會收到安全更新，舊版要記得升級。
- 只相容 Synergy 1；Synergy 3 目前不相容。

**替代方案**

- **Synergy**：Deskflow 的商業下游，付費、有官方支援；Synergy 3 與 Deskflow 不互通。
- **Input Leap**：從 Barrier 延續的分支，README 稱它已不活躍（dead fork）。
- **Barrier**：已停止維護，Input Leap 即為其後繼。
- **Lan Mouse**：Rust 實作，目標是原生前端並與 Deskflow 互通；README 說目前輸入處理方式差異大，尚未相容。
- **Mouse without Borders**：微軟 PowerToys 內建，只支援 Windows 之間共享。

## 🛠️ 項目支援

- **安裝方式**：
  - GitHub Releases：v1.27.0 提供 23 個安裝檔與 `sums.txt`，涵蓋 Windows msi 與免安裝 zip、macOS dmg、Debian、Ubuntu、Fedora、openSUSE、Arch 套件與 Flatpak。
  - macOS：README 推薦 Homebrew，先 `brew tap deskflow/tap`，再 `brew install deskflow`（穩定版）或 `brew install deskflow-dev`（continuous 版）。
  - Linux：Flathub（`org.deskflow.deskflow`）或發行版套件庫的 `deskflow`。
  - Windows：winget 社群套件庫有 `Deskflow.Deskflow`，最新為 1.27.0。v1.27.0 已從 CI 移除自動發佈到 winget 的步驟，之後的更新速度不確定。
  - 另有 `continuous` 預發行版，給想先試新修正的使用者。
- **文檔品質**：README 清楚交代平台需求、macOS 權限、相容性與 FAQ。`docs/` 有設定檔路徑與設定鍵說明、安全政策；建置與貢獻指南放在 wiki。一般使用者的操作教學偏少。
- **社群活躍度**：
  - 2026-12-12 時有 32,468 stars、5,297 forks。
  - 貢獻者 230 位（含匿名提交者；有 GitHub 帳號的為 182 位）。
  - 最新正式版 v1.27.0 於 2026-10-01 發布，前一版 v1.26.0 在 2026-02-16；最近一次提交在 2026-11-28。
  - 討論主要在 Matrix `#deskflow:matrix.org`，另有 Libera Chat IRC 與 GitHub Discussions。
  - repo 的 `AGENTS.md` 禁止 AI agent 直接開 PR、issue 或留言。
- **授權條款**：GPL-2.0，附 OpenSSL exception。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 鍵鼠、剪貼簿、TLS、跨平台都齊；Wayland 仍有已知問題 |
| 易用性 | 4 | GUI 排列螢幕直覺；macOS 權限與簽章步驟較繁瑣 |
| 文檔品質 | 3 | README 與 FAQ 清楚；使用教學少，文件分散在 wiki |
| 社群活躍度 | 5 | 230 位貢獻者、定期發版、公開處理安全通報 |
| 長期前景 | 4 | 有商業下游贊助，同類開源專案中維護最穩定 |

- **推薦程度**：推薦。在 Barrier 停更、Input Leap 不活躍之後，它是仍在積極維護、跨平台最完整的開源鍵鼠共享工具。Wayland 的已知問題與 macOS 的權限、簽章步驟仍有摩擦，所以不列為必備。
- **適合對象**：桌上有多台電腦、想共用一組鍵鼠與剪貼簿的使用者，特別是混用 Windows、macOS、Linux 的開發者，以及正從 Barrier 或 Input Leap 移轉的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/deskflow/deskflow)
- [README](https://github.com/deskflow/deskflow#readme)
- [官方網站](https://deskflow.org)
- [v1.27.0 Release](https://github.com/deskflow/deskflow/releases/tag/v1.27.0)
- [Wayland 已知問題](https://github.com/deskflow/deskflow/discussions/7499)
- [與 Synergy 的關係](https://github.com/deskflow/deskflow/wiki/Relationship-with-Synergy)
- [安全政策](https://github.com/deskflow/deskflow/blob/master/docs/Security.md)
- [Security advisories](https://github.com/deskflow/deskflow/security/advisories)
- [CI 設定](https://github.com/deskflow/deskflow/blob/master/.github/workflows/continuous-integration.yml)
- [Homebrew tap](https://github.com/deskflow/homebrew-tap)
- [Flathub](https://flathub.org/apps/org.deskflow.deskflow)
- [winget 套件清單](https://github.com/microsoft/winget-pkgs/tree/master/manifests/d/Deskflow/Deskflow)
