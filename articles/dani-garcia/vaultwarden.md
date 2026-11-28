---
title: Vaultwarden
summary: 以 Rust 寫成的非官方 Bitwarden 相容伺服器，資源需求低，個人、家庭與小團隊自架密碼庫的常見選擇
discovered: 2026-11-28
repo: dani-garcia/vaultwarden
tags: [rust, security, self-hosted, stable, production]
rating: 推薦
source: 社群
---
# Vaultwarden

## 📌 項目簡介

Vaultwarden 是非官方的 Bitwarden 伺服器實作，以 Rust 寫成，舊名 bitwarden_rs。它實作 Bitwarden 的 Client API，可以直接搭配 Bitwarden 官方的瀏覽器擴充、桌面、行動 App 與 CLI 使用。官方也開放自架 bitwarden/server，個人與小團隊自架時則更常選 Vaultwarden。它的定位是「官方服務太吃資源時的自架選擇」，目標使用者是個人、家庭與小型組織。專案與 Bitwarden, Inc. 沒有關係；README 說明有一位維護者受僱於 Bitwarden，以私人時間參與，貢獻由其他維護者審查。

## ✨ 主要功能

- **核心特色**：
  - 個人密碼庫、資料夾、收藏、附件、垃圾桶、網站圖示與 TOTP 驗證碼。
  - Bitwarden Send、緊急存取（Emergency Access）、主密碼重新提示、個人 API key。
  - 組織功能：集合（collections）、共享、成員角色、群組、事件紀錄、帳號復原與部分企業政策；群組與事件紀錄要另外用環境變數開啟。
  - 兩步驟登入：Authenticator、Email、Duo、YubiKey、FIDO2 WebAuthn。
  - 透過 OpenID Connect 的 SSO；登入後仍需要主密碼。
  - Directory Connector 同步使用者，以及 `/admin` 管理頁面。
  - 內附修改過的官方 web vault，容器啟動後就有網頁介面。
- **技術亮點**：
  - Rust 撰寫，使用 Rocket 網頁框架；資料庫支援 SQLite（預設）、MySQL／MariaDB、PostgreSQL。
  - 單一容器即可執行，映像檔發布在 ghcr.io、docker.io 與 quay.io。
  - 官方說明它的資源需求遠低於官方伺服器；實際記憶體用量 README 與 wiki 沒有給數字（未實測）。
- **使用方式**：用 Docker 或 Docker Compose 啟動容器，設定 `DOMAIN` 並掛載 `/data` 目錄，前面放一台處理 HTTPS 的反向代理。之後在 Bitwarden 官方客戶端的登入畫面選「自架」，填入自己的網址。

## 🎯 使用場景

- **適用情況**：
  - 想用 Bitwarden 的客戶端，但密碼庫要放在自己的伺服器或 NAS。
  - 家庭或小團隊要共用密碼，不想按人頭付訂閱費。
  - 硬體資源有限，例如樹莓派、低階 VPS、NAS 上的容器。
- **目標用戶**：有自架經驗的個人、家庭、小型團隊與 homelab 使用者。
- **實際應用**：在家用伺服器跑 Vaultwarden，以 Caddy 自動取得 Let's Encrypt 憑證，全家用 Bitwarden App 同步密碼，並排程備份資料目錄。

## ⚖️ 優劣分析

**優點**

- 相容官方客戶端，使用者體驗與 Bitwarden 雲端版接近。
- 資源需求低，部署只要一個容器與一個資料目錄。
- 組織、群組、緊急存取、附件等功能都可以免費使用，不需要授權檔。
- 維護活躍：2026 年已發布十多個版本，安全修正會集中寫在 release notes。
- 有公開的安全稽核：德國 BSI 在 CAOS 專案中稽核過 1.30.3 版，ERNW 在 2024 年的滲透測試中回報 3 個漏洞，其中包含一個驗證繞過，已修正。

**限制**

- 非官方實作：Bitwarden 官方客戶端更新後，有時要等 Vaultwarden 跟進。例如 1.37.0 註明 2026.7.0 以上的客戶端需要這一版。
- 回報問題要找 Vaultwarden 社群，不能找 Bitwarden 官方支援。
- 安全公告頻繁：2026 年發布的 GitHub 安全公告有 30 多則，多數是 Medium，High 有 8 則，集中在組織權限、SSO 與網站圖示的 SSRF。這代表有人持續在找漏洞與修補，也代表必須跟著更新（作者的推論）。
- 上述稽核針對的是較舊的版本；目前版本是否有新的完整稽核，wiki 沒有列出，不確定。
- 必須有 HTTPS：web vault 依賴 Web Crypto API，瀏覽器只在安全環境提供。自簽憑證在部分平台不被接受，wiki 也提到行動 App 需要正確設定 OCSP stapling。
- 行動裝置的推播同步要向 bitwarden.com/host 申請 installation ID 與 key，經由 Bitwarden 的推播服務轉送；推播內容包含哪些資料，本文未查證。
- 尚未支援的官方功能（以 wiki 為準）：完整的 Public API／組織 API key（目前只支援 Directory Connector 用到的部分）、以 passkey 登入、新裝置登入保護。自訂角色與部分企業政策（強制 SSO、密碼庫逾時、禁止匯出個人密碼庫）除非有人貢獻，否則不會加入。
- 資料安全由自己負責：README 聲明不對資料遺失負責，備份、更新、防火牆與 admin 頁面的保護都要自己做。

**替代方案**

- **bitwarden/server（官方自架）**：C#／.NET 寫成，授權是 AGPL-3.0 與 Bitwarden License 雙授權，後者只涵蓋 `bitwarden_license` 目錄。Standard 部署由多個容器與 MSSQL 組成，最低需求 2 GB RAM（建議 4 GB）。官方另有單一映像檔的 Bitwarden lite，最低 200 MB RAM，支援 SQLite、PostgreSQL、MySQL／MariaDB，已於 2025 年 12 月結束 beta，但官方表明只供個人與 homelab，不建議商業用途。官方自架本身免費，部分功能要套用付費的授權檔才能解鎖。
- **Bitwarden 官方雲端免費版**：不必自己維護伺服器、憑證與備份，免費方案包含不限裝置與不限數量的密碼，可與另一位使用者共享。
- **1Password**：閉源的商業服務，按訂閱付費，不能自架；家庭與企業方案成熟（未實測）。
- **KeePassXC**：開源的離線桌面密碼管理器，密碼庫是本機的 KDBX 檔案，不需要伺服器。跨裝置同步要靠自己的雲端硬碟或同步工具，行動裝置要另找相容 App（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 官方推薦容器映像檔：`vaultwarden/server`，Docker 與 Podman 都可以用。
  - README 附有 `docker run` 與 Docker Compose 的範例。
  - 也可以自行編譯，或使用社群維護的套件；社群套件可能落後最新版，設定方式也可能不同。
  - HTTPS 建議交給反向代理（wiki 首推 Caddy）；Rocket 內建的 TLS 官方不建議使用。
  - 上線前建議讀 wiki 的 Hardening Guide：關閉公開註冊、以 argon2 雜湊保護 `ADMIN_TOKEN`、設定備份。
- **文檔品質**：GitHub wiki 內容完整，涵蓋 HTTPS、反向代理範例、資料庫後端、SMTP、SSO、推播、備份、Fail2Ban 與強化指南。差異與缺少的功能在 wiki 首頁列得清楚。
- **社群活躍度**：
  - 兩百多名貢獻者（含匿名），沒有封存。
  - 2026 年幾乎每月都有新版，最新版是 2026-11-01 的 1.37.5，含兩則安全修正。
  - 沒有固定發版時程，FAQ 說明由維護者以業餘時間決定。
  - 討論管道有 Matrix、GitHub Discussions 與 Discourse 論壇。
- **授權條款**：AGPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 個人與組織常用功能齊全；passkey 登入、完整 Public API、自訂角色仍缺 |
| 易用性 | 4 | 單一容器就能跑；HTTPS、反向代理與備份要自己處理 |
| 文檔品質 | 4 | wiki 完整，部署與強化都有範例 |
| 社群活躍度 | 5 | 發版頻繁，安全問題回應快，社群管道多 |
| 長期前景 | 4 | 已是自架 Bitwarden 的主流選擇；官方 lite 版縮小了資源差距，要持續跟進官方客戶端 |

- **推薦指數**：推薦。個人、家庭與小團隊想自架密碼庫，又想用 Bitwarden 的客戶端時，Vaultwarden 部署最簡單、功能也夠用。它是非官方實作，安全公告不少，必須能固定更新、做好 HTTPS 與備份。沒有維運能力的人，用 Bitwarden 官方雲端版比較安全。
- **適合對象**：有基本自架經驗、願意自己負責更新與備份的個人、家庭與小型團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/dani-garcia/vaultwarden)
- [README](https://github.com/dani-garcia/vaultwarden#readme)
- [Wiki 首頁（支援與缺少的功能）](https://github.com/dani-garcia/vaultwarden/wiki)
- [Wiki：Enabling HTTPS](https://github.com/dani-garcia/vaultwarden/wiki/Enabling-HTTPS)
- [Wiki：Hardening Guide](https://github.com/dani-garcia/vaultwarden/wiki/Hardening-Guide)
- [Wiki：Audits](https://github.com/dani-garcia/vaultwarden/wiki/Audits)
- [Wiki：FAQs](https://github.com/dani-garcia/vaultwarden/wiki/FAQs)
- [Wiki：行動裝置推播](https://github.com/dani-garcia/vaultwarden/wiki/Enabling-Mobile-Client-push-notification)
- [GitHub 安全公告](https://github.com/dani-garcia/vaultwarden/security/advisories)
- [1.37.5 release notes](https://github.com/dani-garcia/vaultwarden/releases/tag/1.37.5)
- [1.37.0 release notes](https://github.com/dani-garcia/vaultwarden/releases/tag/1.37.0)
- [ERNW 漏洞揭露](https://insinuator.net/2024/11/vulnerability-disclosure-authentication-bypass-in-vaultwarden-versions-1-32-5/)
- [bitwarden/server](https://github.com/bitwarden/server)
- [Bitwarden 官方自架（Linux Standard 部署）](https://bitwarden.com/help/install-on-premise-linux/)
- [Bitwarden lite](https://bitwarden.com/help/install-and-deploy-lite/)
- [Bitwarden 自架授權](https://bitwarden.com/help/licensing-on-premise/)
- [Bitwarden 方案與價格](https://bitwarden.com/pricing/)
