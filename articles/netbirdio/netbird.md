---
title: NetBird
summary: 以 WireGuard 為基礎的點對點私有網路，集中管理存取控制，可用雲端版或完整自架
discovered: 2026-04-04
repo: netbirdio/netbird
homepage: https://netbird.io
tags: [golang, security, devops, self-hosted, stable]
rating: 推薦
source: 其他
---
# NetBird

## 📌 項目簡介

NetBird 把點對點的 WireGuard 私有網路與集中式的存取控制放在同一個平台。每台機器裝上用戶端後，會自動找到彼此並建立加密通道，不用開防火牆連接埠、架 VPN 閘道或手動交換金鑰。管理者在網頁介面用群組與規則決定誰能連到哪裡，並可接上公司的身分提供者（IdP）做 SSO 與 MFA。它可以直接用官方的 NetBird Cloud，也可以把控制平面完整自架，常被拿來當 Tailscale 的開源替代品。

## ✨ 主要功能

- **核心特色**：
  - 點對點連線，打洞失敗時自動改走 relay；支援 kernel WireGuard。
  - 存取控制：群組與規則、裝置狀態檢查（posture checks）、定期重新驗證、活動紀錄。
  - 身分整合：SSO 與 MFA，可接 Google、Microsoft、Okta 等 IdP，或自架的 IdP。
  - 網路功能：路由到外部網段、exit node、私有 DNS、自訂 DNS zone、IPv6 雙堆疊。
  - 進階功能：中央管控的 SSH、瀏覽器內的 SSH 與 RDP、自動 TLS 的反向代理、以 Rosenpass 提供抗量子加密。
  - 自動化：公開 API、setup key 批次註冊機器、Terraform provider、Ansible collection。
- **技術亮點**：
  - 用 Go 寫成。架構分成用戶端、Management（網路狀態與設定）、Signal（交換連線資訊）與 Relay 服務。
  - 用 pion/ice 做 ICE 協商，透過 STUN 找連線候選，Signal 傳遞的訊息是端對端加密。
- **使用方式**：在各台機器安裝用戶端並登入，在管理介面設定群組與存取規則，機器就能互連。

## 🎯 使用場景

- **適用情況**：
  - 遠端團隊要安全連到公司內網或測試環境，不想維護傳統 VPN 閘道。
  - 機器分散在多雲、機房與家中，要建立一張統一的私有網路。
  - 需要依身分與裝置狀態控管存取，往零信任架構走。
- **目標用戶**：DevOps 與 IT 管理者、遠端團隊、home lab 使用者。
- **實際應用**：開發者筆電、雲端 VM 與家中 NAS 加入同一張網路，用存取規則限制只有特定群組能連資料庫主機。

## ⚖️ 優劣分析

**優點**

- 用戶端安裝後自動建立連線，日常不用碰 WireGuard 設定。
- 控制平面可以完整自架，資料與金鑰管理不依賴第三方。
- 平台支援很廣：Linux、macOS、Windows、iOS、Android、Apple TV、Android TV、FreeBSD，以及 pfSense、OPNsense、OpenWrt、MikroTik、Synology、TrueNAS 等。
- 發版頻繁，功能持續增加。

**限制**

- 版本號還在 0.x，尚未發布 1.0。
- 自架需要一台有公開網域的 Linux VM，並開放 TCP 443 與 UDP 3478。
- 部分功能有授權限制：自架時，SCIM 使用者佈建、流量事件紀錄、事件串流到 SIEM、EDR 整合、peer approval 需要企業商業授權；MSP 功能只在雲端版。
- 雲端版免費方案限 5 位使用者、100 台機器，更多要付費。
- `main` 分支在開發期間可能不穩定，README 建議使用 release 版本。

**替代方案**

- **Tailscale**：同樣基於 WireGuard，使用體驗成熟；控制平面是閉源 SaaS，自架要靠社群的 Headscale（未實測）。
- **ZeroTier**：自有協定的虛擬網路，也能自架控制器（未實測）。
- **原生 WireGuard**：最輕量，但金鑰、路由與存取控制都要自己管理。

## 🛠️ 項目支援

- **安裝方式**：
  - 雲端版：從官網下載用戶端，用 Google、Microsoft、GitHub 或 email 註冊後即可使用。
  - 自架：執行官方的快速安裝腳本，產生 Docker Compose 設定；內建 Dex 管理本機使用者，不必另外架 IdP，也可以再加上外部 SSO。需求是至少 1 CPU、2GB RAM 的 Linux VM 與一個公開網域。
  - 另有 Kubernetes 與各 NAS、路由器平台的安裝說明。
- **文檔品質**：官方文件站涵蓋安裝、管理、自架與各平台設定，也有架構說明與 API 文件。
- **社群活躍度**：
  - 上百名貢獻者，最近一個月內有多個正式版與 release candidate。
  - 問題回報採「先討論」流程：bug 與功能需求先開 GitHub Discussions，確認後才轉成 issue。
  - 有 Discord 與官方論壇；專案曾參與德國聯邦教研部贊助的 StartUpSecure 計畫。
- **授權條款**：混合授權，GitHub 因此顯示 NOASSERTION。
  - `management/`、`signal/`、`relay/` 目錄是 AGPLv3。
  - 其餘部分（含用戶端）是 BSD-3-Clause。
  - 貢獻程式碼需要簽署 CLA。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 連線、存取控制、DNS、SSH 都有；部分企業功能要商業授權 |
| 易用性 | 5 | 用戶端裝好即連線，自架有一鍵腳本 |
| 文檔品質 | 4 | 官方文件完整，涵蓋多種平台 |
| 社群活躍度 | 4 | 發版頻繁，有公司全職開發 |
| 長期前景 | 4 | 有商業模式支撐；版本仍在 0.x |

- **推薦指數**：推薦。想要 Tailscale 式的使用體驗、又要能完整自架控制平面時，NetBird 是很好的選擇；需要 SCIM、SIEM 串流等企業功能時，要評估商業授權。
- **適合對象**：要建立跨地點私有網路的小型團隊、DevOps 工程師與 home lab 使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/netbirdio/netbird)
- [README](https://github.com/netbirdio/netbird#readme)
- [官方網站](https://netbird.io)
- [官方文件](https://docs.netbird.io/)
- [自架快速安裝](https://docs.netbird.io/selfhosted/selfhosted-quickstart)
- [雲端版與自架版差異](https://docs.netbird.io/selfhosted/self-hosted-vs-cloud-netbird)
- [價格方案](https://netbird.io/pricing)
- [授權檔案](https://github.com/netbirdio/netbird/blob/main/LICENSE)
