---
title: Voltius
summary: 以 Rust 與 Tauri 打造的 SSH／SFTP 客戶端，免帳號、端對端加密同步，開源版 Termius
discovered: 2026-10-04
repo: VoltiusApp/voltius
homepage: https://voltius.app
tags: [rust, devops, desktop, self-hosted, beta]
rating: 觀望
source: 其他
---
# Voltius

## 📌 項目簡介

Voltius 是跨平台的終端連線管理工具，涵蓋 SSH、SFTP、FTP、WebDAV 與 Serial Console，目標是取代閉源、進階功能需付費的 Termius。它主打本地優先：不用註冊帳號就能使用，資料可完整匯出成 JSON，同步一律端對端加密。桌面版用 Rust 與 Tauri 2 打造，另有 Android 與 iOS 版。repo 在 2026 年 4 月建立，README 標示為 early beta，版本號仍在 0.x。

## ✨ 主要功能

- **核心特色**：
  - SSH：Jump Host、agent forwarding、SOCKS／HTTP proxy、port knocking、關鍵字高亮；本機、遠端與動態 port forwarding。
  - 持久化 Session：預設在遠端用 tmux 或 screen 包裝，斷線不中斷；分頁、分割窗格與 scrollback 在重啟後還原。
  - 檔案：雙窗格 SFTP、FTP 與 WebDAV，支援主機對主機、拖放與續傳。
  - 本機終端（Bash、Zsh、PowerShell、WSL 等）與 Serial Console，限桌面版。
  - 容器與監控：Docker、Proxmox LXC、CPU／記憶體／磁碟即時數據與程序管理。
  - Snippet：可帶變數、組成序列，並同時送到多個窗格。
  - 匯入：Termius、MobaXterm、PuTTY／KiTTY、SecureCRT、ZOC、CSV 與 `~/.ssh/config`；可匯出 JSON 或 CSV。
- **技術亮點**：
  - 加密：Argon2id 加 HKDF-SHA256 衍生金鑰，XChaCha20-Poly1305 加密；同一個 crypto crate 編譯成 WASM 給網頁入口用，伺服器只拿得到 `auth_key`。
  - 金庫解鎖三種層級：OS Keychain（純本地）、Master Password、Voltius 帳號。
  - 免費同步：區域網路裝置直連（Noise 協定，不經伺服器），或經由自己的 GitHub Gist、Cloudflare、S3 儲存。
  - MCP Server：讓 Claude Code、Cursor、VS Code 等 AI 客戶端操作主機與檔案；README 列 94 個工具，預設關閉、只接受本機連線。
  - 外掛與主題：官方外掛市集或自己的 repo，內建主題編輯器。
  - `voltius-cli` 可用腳本設定；可依機器鎖定設定，並透過 MDM 派送政策。
  - 技術棧：前端 React 19、TypeScript、Tailwind；桌面與行動版 Rust 與 Tauri 2；同步伺服器 Axum 與 PostgreSQL；終端用 xterm.js，SSH 用 russh。
- **使用方式**：安裝後免註冊即可新增主機，或從 Termius 等工具匯入；用 Command Palette 跳到主機、Session 或 Snippet。

## 🎯 使用場景

- **適用情況**：
  - 管理數十台以上主機，需要資料夾、標籤與跨裝置同步。
  - home lab 的日常維運：Proxmox LXC、Docker 主機。
  - 網路設備與嵌入式裝置：用 Serial Console 除錯。
  - 想離開 Termius 訂閱、把連線資料留在自己手上。
  - 讓 AI coding agent 在受控權限下操作遠端主機。
- **目標用戶**：SRE、DevOps、系統管理員、home lab 玩家，以及重視資料可攜性的個人開發者。
- **實際應用**：從 Termius 匯入整套主機與金鑰，改用 Gist 或區域網路免費同步；用 Snippet 序列對多台主機批次執行指令。

## ⚖️ 優劣分析

**優點**

- 資源占用低：README 自測閒置時約 110MB 記憶體、安裝約 45MB（Windows Server 2025、冷啟動 90 秒後，不含 WebView2），未經第三方驗證。
- 免費版功能多：SSH、SFTP、持久化 Session、Snippet、外掛、MCP 與三種自備儲存的同步都免費。
- 沒有供應商鎖定：多來源匯入，JSON 完整匯出。
- 加密設計公開：README 附同步架構圖與演算法參數。
- 迭代極快：幾乎每天發版，CHANGELOG 遵循 Keep a Changelog，說明詳細。
- 自架同步伺服器可解鎖全部團隊功能，不用付費方案（依官方文件）。

**限制**

- 仍是 beta：版本號未達 1.0，改動頻繁。
- 會有破壞性變更：例如 v0.45.0 起團隊金庫一律啟用逐物件權限，0.43.0 以前的成員必須升級才能開啟；團隊導入要管控版本。
- Windows 安裝檔尚未做程式碼簽章，SmartScreen 會警告；macOS 版已有 Apple 簽章與公證。
- 維護者高度集中：提交幾乎都來自作者 kipavy 一人，bus factor 低。
- 付費功能：Voltius Cloud 即時同步、跨裝置接續 Session 與終端共享需要 Pro 以上；團隊金庫需要 Teams；自訂角色與逐成員權限需要 Business。
- 尚未支援 X11 forwarding，也沒有內建 AI 助理。
- 核心是 AGPL-3.0：修改自架伺服器並在內部網路提供服務時，官方文件說要公開修改；Business 方案附內部使用的例外授權。
- 專案歷史不到一年，社群規模小，長期維護性未知。

**替代方案**

- **Termius**：功能成熟、各平台齊全；同步與進階功能需付費，也不能匯出資料。
- **Tabby**：MIT 授權，Electron 架構，外掛生態成熟，支援 X11 forwarding（未實測）。
- **Termix**：Apache-2.0，Web 架構，Session 在自架伺服器上執行，適合瀏覽器存取（未實測）。
- **Reach**：MIT，同樣是 Rust 加 Tauri，團隊金庫透過自己的 Turso 資料庫免費使用（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Linux：官方安裝腳本加入 GPG 簽章的 apt／dnf 套件庫（amd64、arm64），Arch 用社群維護的 AUR `voltius-bin`，另有社群維護的 Flatpak（FlatPark）；預建套件需要 glibc 2.39 以上。
  - macOS：Homebrew Cask。
  - Windows：winget，或從官網下載 `.msi`、`.exe`。
  - Android：Google Play、Obtainium 或 GitHub 上的 APK，需要 Android 7.0 以上的 arm64 裝置。
  - iOS：App Store，iOS 16 以上。
  - 自架同步伺服器：官方文件提供 Docker Compose 與 Railway 部署方式。
  - 原始碼建置需要 Node.js 24 以上、pnpm、Rust stable 與 Tauri 前置套件，另提供 Docker 跨平台編譯映像。
- **文檔品質**：README 涵蓋功能、競品比較表、加密架構與建置說明。另有文件站 docs.voltius.app，包含自架與 CLI 參考；部落格有 SFTP 加速、MCP 等專題。CHANGELOG 每版都交代問題成因。
- **社群活躍度**：
  - 十多名貢獻者，社群協助翻譯，介面支援 7 種語言。
  - 有官方外掛市集 repo（VoltiusApp/marketplace）。
  - open issue 少，回應與修正快。
- **授權條款**：核心程式 AGPL-3.0，外掛 MIT。商業模式是 open-core：個人功能免費，即時雲端同步與團隊功能走付費方案或自架。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 免費版已涵蓋 Termius 付費方案的大部分功能 |
| 易用性 | 4 | GUI 直覺、可一鍵匯入；功能多，設定項目也多 |
| 文檔品質 | 4 | README、文件站、CHANGELOG 都完整 |
| 社群活躍度 | 3 | 更新極快，但維護者集中、社群規模小 |
| 長期前景 | 3 | 歷史不到一年、仍是 beta，會有破壞性變更 |

- **推薦程度**：觀望。功能與迭代速度亮眼，個人可以試用，特別是想離開 Termius 的人。但專案仍是 beta、歷史短、開發集中在一人；團隊正式導入建議等 1.0，或至少先鎖定版本。
- **適合對象**：想擺脫 Termius 訂閱的個人開發者與 SRE、home lab 玩家，以及想讓 AI agent 受控操作遠端主機的人。需要 X11 forwarding 或完整程式碼簽章的企業環境不適合。

## 🔗 參考來源

- [GitHub repo](https://github.com/VoltiusApp/voltius)
- [README](https://github.com/VoltiusApp/voltius#readme)
- [官方網站與定價](https://voltius.app)
- [官方文件](https://docs.voltius.app)
- [自架文件](https://docs.voltius.app/self-hosting/)
- [CHANGELOG](https://github.com/VoltiusApp/voltius/blob/main/CHANGELOG.md)
- [最新 release](https://github.com/VoltiusApp/voltius/releases/latest)
- [官方外掛市集](https://github.com/VoltiusApp/marketplace)
