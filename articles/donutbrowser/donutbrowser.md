---
title: Donut Browser
summary: 開源的反偵測多設定檔瀏覽器，每個設定檔有獨立的指紋、Cookie 與代理
discovered: 2026-04-30
repo: donutbrowser/donutbrowser
homepage: https://donutbrowser.com
tags: [rust, typescript, desktop, security, beta]
rating: 可參考
source: 其他
---
# Donut Browser

## 📌 項目簡介

Donut Browser 是反偵測（anti-detect）瀏覽器，用來管理大量互相隔離的瀏覽器設定檔。每個設定檔有自己的瀏覽器指紋、Cookie 與代理，網站看到的是不同的裝置，難以把這些帳號關聯起來。管理程式以 Tauri（Rust 與 TypeScript）開發，支援 macOS、Windows 與 Linux。實際的瀏覽器引擎是 Wayfern，一個在引擎層設定指紋的 Chromium 分支；管理程式以 AGPL-3.0 開源，Wayfern 引擎則是專有軟體。

## ✨ 主要功能

- **核心特色**：
  - 本機設定檔數量不限，可分組、加標籤、用範本批次建立；刪除的設定檔在垃圾桶保留 30 天。
  - 每個設定檔一組指紋，可以在任何電腦上回報 macOS、Windows 或 Linux 的身分。
  - 每個設定檔各自的代理或 VPN：HTTP、HTTPS、SOCKS4、SOCKS5，以及 WireGuard、VLESS、VMess、Trojan、Hysteria2。
  - 啟動前比對代理出口的時區與語言，和指紋不一致就擋下。
  - 每個設定檔可以設 DNS 封鎖清單，擋廣告、追蹤器與惡意網域。
  - 從 Chrome、Edge、Brave 匯入 Cookie、登入資訊與擴充套件；設為預設瀏覽器後，每個外部連結都會詢問要用哪個設定檔開。
- **技術亮點**：
  - 指紋在 Chromium 引擎內設定，不靠注入頁面的腳本。
  - 本機 REST API（`127.0.0.1:10108`）管理設定檔；啟動的設定檔提供 CDP 端點，可接 Playwright、Puppeteer、Selenium。
  - 支援 MCP，可讓 AI agent 在設定檔裡操作，使用者隨時接手。
  - 選用的同步功能採端對端加密，同步伺服器可以用 Docker 自架。
- **使用方式**：安裝後在主畫面建立設定檔，指定指紋與代理，再一鍵啟動。

## 🎯 使用場景

- **適用情況**：
  - 把工作、個人與測試用的瀏覽身分徹底分開。
  - 需要同時登入同一服務的多個帳號，例如代管多個客戶的社群帳號。
  - 測試網站在不同地區、不同裝置指紋下的行為。
  - 讓 AI agent 或自動化腳本在隔離的設定檔中執行。
- **目標用戶**：社群與廣告代操人員、需要測試指紋與地區的開發者、重視隔離的隱私使用者。
- **實際應用**：每個客戶帳號一個設定檔，各自綁定代理；用 Playwright 連到設定檔跑自動化測試。

## ⚖️ 優劣分析

**優點**

- 商業反偵測瀏覽器通常按月收費；Donut 的免費方案就包含不限數量的本機設定檔、指紋與代理。
- 隱私設計清楚：不需要帳號，沒有遙測，設定檔可加密或設為用完即刪。
- 安裝管道齊全，Linux 有 deb、rpm、AppImage、Flatpak、Snap。
- 開發節奏很快，正式版與 nightly 頻繁發布。

**限制**

- 不是完全開源：Wayfern 引擎是專有軟體，團隊協作功能也不開源。瀏覽器本身的指紋行為無法從原始碼查證。
- 重要功能要付費：透過 API 啟動與自動化設定檔、遠端 MCP、內建 agent、雲端備份都在付費方案（Solo 每月 29 美元起）。
- 商用條款不一致：程式碼採 AGPL-3.0，定價頁卻把「商業使用」列為付費方案的項目，FAQ 則說 Pro 以上附商業授權。商用前要自行確認條款。
- 版本仍在 0.x，發版頻繁，介面與功能變動快；開發集中在一名主要維護者。
- macOS 只提供 Apple Silicon 版本。
- 反偵測工具有明顯的濫用風險：大量假帳號、規避封鎖、詐騙與刷量都可能用到這類工具。多數網站的服務條款禁止多帳號或規避偵測，使用前要確認是否違反服務條款與當地法規。

**替代方案**

- **Firefox Multi-Account Containers**：只隔離 Cookie 與登入狀態，不偽造指紋，適合單純的身分分離（未實測）。
- **瀏覽器內建的多設定檔**：Chrome、Edge 都能建立多個設定檔，免費但指紋相同。
- **Multilogin、GoLogin 等商業反偵測瀏覽器**：功能與團隊協作成熟，按月收費（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - GitHub Releases：macOS（Apple Silicon dmg）、Windows（安裝檔與免安裝版）、Linux（deb、rpm、AppImage、Flatpak、Snap，含 ARM64 版本）。
  - 套件管理器：macOS `brew install --cask donut`；Linux 用官網的 install.sh 加入 apt 或 dnf 套件庫；也可用 Nix。
  - 每個版本附 SHA256SUMS.txt 供驗證下載。
- **文檔品質**：README 完整，涵蓋安裝、疑難排解、功能與自動化範例。官網有 quickstart、Playwright 與 MCP 的指南，並提供 Python 與 Node.js 的 REST API 用戶端。
- **社群活躍度**：
  - 主要由一名開發者推動，少數外部貢獻者參與；以 GitHub Issues 與 Discussions 收問題。
  - 最新正式版為 v0.36.0（2026-11），另有頻繁發布的 nightly 版本。
  - repo 附有貢獻者授權協議（CLA），貢獻程式碼前要先看過。
- **授權條款**：管理程式為 AGPL-3.0；Wayfern 引擎為專有軟體；Pro 以上方案附免除 AGPL 義務的商業授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 設定檔、指紋、代理、自動化都有；自動化與雲端要付費 |
| 易用性 | 4 | 介面完整，建立與啟動設定檔直觀 |
| 文檔品質 | 4 | README 與官網指南詳細 |
| 社群活躍度 | 3 | 發版頻繁，但開發集中在一人 |
| 長期前景 | 3 | 商業模式清楚；核心引擎專有，0.x 版本變動大 |

- **推薦指數**：可參考。需要多身分隔離或指紋測試時，它是商業反偵測瀏覽器的低成本替代方案。核心引擎不開源、自動化要付費，加上濫用與違反服務條款的風險，不適合當成一般用途推薦。
- **適合對象**：有正當多帳號管理或指紋測試需求、清楚了解相關服務條款的使用者與開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/donutbrowser/donutbrowser)
- [README](https://github.com/donutbrowser/donutbrowser#readme)
- [官方網站與 FAQ](https://donutbrowser.com)
- [定價方案](https://donutbrowser.com/pricing)
- [Quickstart 文件](https://donutbrowser.com/docs/quickstart)
- [v0.36.0 release notes](https://github.com/donutbrowser/donutbrowser/releases/tag/v0.36.0)
- [Wayfern](https://wayfern.com)
