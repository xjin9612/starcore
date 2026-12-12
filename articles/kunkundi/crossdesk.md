---
title: CrossDesk
summary: C++ 跨平台遠端桌面，瀏覽器、手機、終端都能控制，有桌面牆群控與 MCP，可自架
discovered: 2026-12-12
repo: kunkundi/crossdesk
homepage: https://www.crossdesk.cn
tags: [cpp, dev-tools, desktop, self-hosted]
rating: 推薦
source: 社群
---
# CrossDesk

## 📌 項目簡介

CrossDesk 是一套開源的跨平台遠端桌面軟體，用 C++ 撰寫。被控端支援 Windows、macOS、Linux。控制端除了桌面版，還有瀏覽器、iOS、Android 與終端 CLI。它的底層是作者自寫的即時通訊庫 MiniRTC，連線先嘗試 P2P，不通時改走 TURN 中繼。和多數同類工具相比，它多了幾項少見的功能：同時預覽與群控多台電腦的 DeskHub 桌面牆、在終端機裡看遠端畫面的 CLI，以及讓 AI Agent 透過 MCP 操作遠端電腦。信令與中繼服務可以自架，也可以只在局域網內用 IP 直連。

## ✨ 主要功能

- **核心特色**：
  - 兩種連線方式：輸入 9 位數設備 ID 加密碼，或在局域網、VPN 內用 IP 位址、埠號與密碼直連。IP 直連由被控端在本機驗證，不經過信令伺服器。
  - DeskHub 桌面牆：多台設備即時預覽、分組、放大後接手控制、群組輸入、批次傳檔。可設定總頻寬預算，放大的畫面優先分配。
  - 雙欄檔案瀏覽器：雙向傳輸檔案與資料夾。1.7.10 起也能在本機檔案總管與遠端視窗之間雙向拖放。
  - 臨時密碼邀請：設定有效期與可連線次數，產生後複製給對方。
  - 可信設備限制（預設關閉）：除了密碼，控制端還要持有被控端認可的配對私鑰。
  - 無人值守：Windows 透過 CrossDesk Service 在登入前就能遠控；Linux 支援無頭模式，可共用既有桌面或另開 Xvfb / Xfce 工作階段；沒接螢幕的 Mac 會自動建立虛擬顯示器。
  - 影音：預設在雙方都支援時用 H.265，否則退回 H.264，也可選 AV1；支援的被控端擷取率最高 144 FPS。另有遠端音訊與麥克風轉送。
- **技術亮點**：
  - 媒體走 DTLS-SRTP，信令走 TLS。IP 直連強制視訊、音訊與資料都完成 SRTP 協商才開放連線。
  - 應用內更新的清單用 Ed25519 簽章，安裝前驗證簽章、大小與 SHA-256。
  - Windows 安裝包由 SignPath Foundation 的憑證簽章；release 工作流程對 macOS 安裝包做 Developer ID 簽章與公證；Android APK 用發布金鑰簽章。
  - 終端 CLI 以 ANSI 字元畫面顯示遠端桌面，支援 Kitty 或 Sixel 圖形協定的終端可顯示像素畫面。
  - MCP 服務最多同時管理 8 個設備工作階段，提供截圖、鍵鼠操作、剪貼簿與檔案工具。使用者可即時觀看、暫停 Agent 或手動接管。
- **使用方式**：被控電腦安裝並啟動 CrossDesk，在「本桌面」看到 ID 與密碼。控制端在桌面版、手機或 Web Client 輸入 ID 與密碼即可連線。終端用 `npx @chunkdash/crossdesk-cli@latest <設備ID>` 連線，預設唯讀、靜音。

## 🎯 使用場景

- **適用情況**：
  - 從瀏覽器或手機臨時連回家中、辦公室的電腦，控制端不想安裝軟體。
  - 同時盯多台機器，例如實驗室、門市或測試機群，需要一面牆看全部、必要時接手。
  - 只在局域網或自家 VPN 內使用，不想經過任何外部伺服器。
  - 讓 Codex 等 Agent 操作一台遠端電腦，人在旁邊即時監看。
  - 管理沒接螢幕的 Linux 伺服器或 Mac mini。
- **目標用戶**：需要自架遠端桌面的個人與小團隊、要同時管理多台機器的維運人員、想實驗 Agent 操作桌面的開發者。
- **實際應用**：家用 NAS 旁的 Linux 主機裝 Xfce 虛擬桌面套件，用 IP 直連從手機連入；出門在外時改用設備 ID 透過自架的信令與 TURN 服務連線。

## ⚖️ 優劣分析

**優點**

- 控制端涵蓋桌面、瀏覽器、iOS、Android 與終端，選擇比多數開源方案多。
- DeskHub 群控、終端 CLI 與 MCP 是同類開源專案少見的功能。
- 局域網 IP 直連完全不依賴外部服務，隱私與延遲都較好。
- 伺服器端 crossdesk-server 與 Web 端 crossdesk-web-client 都開源，可以整套自架。
- 開發非常活躍：2026-11-12 到 2026-12-12 的提交超過 100 個，release 約每幾天一版。
- 文件完整，安全設計寫得具體，連加密的相容例外都寫進架構文件。

**限制**

- 「瀏覽器免安裝」只限控制端：Web、iOS、Android 都只能控制別人，被控端必須安裝 Windows、macOS 或 Linux 桌面版。
- ID 連線為了相容舊版，加密不是無條件的。對端沒有 DTLS 指紋時會關閉 SRTP 走明文；有指紋但沒宣告能力時只有視訊加密。IP 直連沒有這個例外。
- 預設的信令、中繼與版本檢查服務由專案維護者提供。依 PRIVACY.md，服務端會保存設備身份、上下線時間、客戶端版本與運行日誌。
- 即使自架信令與 TURN，客戶端仍會連作者的版本檢查服務（PRIVACY.md 明載）。
- 實質上是單一作者專案：36 位貢獻者中，作者 kunkundi 有 2,130 個 commit，第二名只有 20 個。Windows 簽章的提交者、審查者與核准者也都是作者本人。
- HarmonyOS、終端 CLI 與 MCP 仍標示為開發中。CLI 不支援 IP 直連、音訊、檔案傳輸，也連不上開啟可信設備限制的被控端。
- Linux 的遠端解析度切換只支援 X11，Wayland 不支援。
- iOS 的 GitHub 產物沒有簽章，一般使用者要從 App Store 安裝。
- README 開頭放了 LLM API 中轉服務的贊助廣告，與軟體本身無關。
- 部分平台文件（CLI、MCP、Android、HarmonyOS）只有中文。

**替代方案**

- **RustDesk**：同樣開源、可自架的跨平台遠端桌面，2020 年起開發，2026-12-12 約 13.5 萬 stars，AGPL-3.0。本文沒有逐項比對兩者功能。
- **Parsec**：以低延遲串流著稱，適合遊戲與創作；閉源，不能自架。
- **AnyDesk、TeamViewer**：商業方案，企業管理功能成熟；閉源，連線經由廠商伺服器。

## 🛠️ 項目支援

- **安裝方式**：
  - 從官網或 GitHub Releases 下載：Windows 有 x64、x86 安裝包與免安裝版；macOS 有 Intel 與 Apple Silicon 的 `.pkg`；Linux 有 amd64、arm64 的 `.deb`，分一般版與附 Xfce 的虛擬桌面版。
  - iOS 從 App Store 安裝；Android 安裝簽章過的 APK。
  - 控制端也可以直接開 Web Client，不必安裝。
  - 終端 CLI：`npm install -g @chunkdash/crossdesk-cli@latest`，需要 Node.js 22 以上。
  - 從原始碼建置用 Xmake 3.1.1 以上，clone 時要帶 submodule。
  - 自架：依 crossdesk-server 的說明用 Docker Compose 部署信令與 Coturn，兩端都設定同一組伺服器。
- **文檔品質**：README 有英、中、日、俄四種語言，涵蓋快速上手、IP 直連、可信設備、自架與無人值守。`docs/` 下另有使用手冊、FAQ、建置指南、更新機制與連線架構文件。每個 release 附中英文更新說明與對應的原始碼版本。
- **社群活躍度**：
  - 2026-12-12 的數字：13,572 stars、1,477 forks、300 個未關閉的 issue 與 PR。
  - 最新版 v1.7.10-20261211，於 2026-12-10 發布（UTC）。
  - 有 36 位貢獻者，但開發集中在作者一人。
  - 曾被 HelloGitHub、阮一峰週刊與 LinuxDo 社群介紹。
- **授權條款**：主程式 GPL-3.0-only。MiniRTC、crossdesk-server 與 crossdesk-web-client 為 LGPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 多種控制端、群控、檔案傳輸、無人值守、CLI 與 MCP 都有 |
| 易用性 | 4 | ID 加密碼即可連線；自架與無頭模式需要一定的網路知識 |
| 文檔品質 | 5 | 多語 README、使用手冊、架構文件與 release 說明俱全 |
| 社群活躍度 | 4 | stars 多、更新頻繁；開發幾乎只靠作者一人 |
| 長期前景 | 3 | 工程投入扎實；單一作者風險高，預設服務也依賴作者營運 |

- **推薦程度**：推薦。功能廣度與安全文件的完整度在開源遠端桌面中突出，局域網直連與整套自架也讓它能脫離作者的服務使用。但 ID 連線對舊版的明文相容、預設服務由個人營運、單一作者維護，三點都讓它還不到必備。重視隱私時，建議用 IP 直連或自架，並確認兩端都是新版。
- **適合對象**：想自架遠端桌面的個人與小團隊、需要同時看管多台機器的維運人員，以及想讓 AI Agent 操作遠端桌面的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/kunkundi/crossdesk)
- [README](https://github.com/kunkundi/crossdesk#readme)
- [官方網站](https://www.crossdesk.cn)
- [Web Client](https://web.crossdesk.cn/)
- [v1.7.10-20261211 release](https://github.com/kunkundi/crossdesk/releases/tag/v1.7.10-20261211)
- [PRIVACY](https://github.com/kunkundi/crossdesk/blob/dev/PRIVACY.md)
- [連線架構文件](https://github.com/kunkundi/crossdesk/blob/dev/docs/connection-architecture.md)
- [更新機制文件](https://github.com/kunkundi/crossdesk/blob/dev/docs/UPDATER.md)
- [自架指南](https://github.com/kunkundi/crossdesk/blob/dev/docs/SELF_HOSTING_EN.md)
- [建置指南](https://github.com/kunkundi/crossdesk/blob/dev/docs/BUILD_EN.md)
- [MiniRTC](https://github.com/kunkundi/minirtc)
- [crossdesk-server](https://github.com/kunkundi/crossdesk-server)
- [crossdesk-web-client](https://github.com/kunkundi/crossdesk-web-client)
- [CLI npm 套件](https://www.npmjs.com/package/@chunkdash/crossdesk-cli)
