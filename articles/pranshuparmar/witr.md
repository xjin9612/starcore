---
title: witr
summary: 回答「這個東西為什麼在跑」的跨平台 CLI／TUI，把 process、port、容器或檔案追溯到啟動它的源頭
discovered: 2026-08-29
repo: pranshuparmar/witr
homepage: https://pranshuparmar.github.io/witr/
tags: [golang, cli-tools, devops, debugging, stable]
rating: 推薦
source: 其他
---
# witr

## 📌 項目簡介

witr（Why Is This Running）只解決一個問題：某個 process、service 或佔用 port 的東西，到底是誰把它拉起來、又是誰讓它一直活著。`ps`、`top`、`lsof`、`ss`、`systemctl`、`docker ps` 只呈現「什麼在跑」，原因要靠人跨工具手動拼湊。witr 把 port、service、容器與檔案都對應回 PID，再往上建出因果鏈，一次回答四件事：什麼在跑、怎麼啟動的、誰在維持它、它屬於哪個情境。結果可以是給人讀的單頁報告、給腳本與 AI agent 用的 JSON，或互動式 TUI。官網是可以直接在瀏覽器裡操作模擬主機的練習場。

## ✨ 主要功能

- **核心特色**：
  - 因果鏈：`Why It Exists` 區塊直接畫出 `systemd (pid 1) → pm2 (pid 5034) → node (pid 14233)` 這樣的祖先鏈；啟動它的 process 已結束時會標出斷點，不把收養它的 process 誤當成來源。
  - 查詢維度：名稱（預設子字串比對，`-x` 精確比對）、`--pid`、`--port`、`--file`、`--container`，可重複、可混用。
  - 來源判定：只選一個主要來源，涵蓋 systemd unit（含 timer 排程）、launchd、SSH session、docker、pm2、cron、互動 shell（偵測 tmux／screen）、Snap／Flatpak；判斷不出來就回報 `unknown`，不亂猜。
  - 情境資訊：工作目錄、Git repo 與分支、容器名稱與映像、socket 與連線、對外或內部綁定。
  - 警告：以 root 執行、非 root 卻帶危險 capability、監聽 `0.0.0.0`、重啟超過 5 次、執行超過 90 天、從 `/tmp` 等可疑目錄執行、執行檔已刪除、`LD_PRELOAD`／`DYLD_*` 注入跡象等。
  - 互動式 TUI：不帶參數或加 `-i` 進入，有 Processes、Ports、Containers、Locks 四個分頁，支援滑鼠、排序、過濾、自動更新；Unix 上可直接送 signal 或調整優先權。
- **技術亮點**：
  - 容器涵蓋 Docker（含 compose 對應）、Podman、nerdctl、Kubernetes／crictl、containerd、Colima、Incus、LXC、LXD、FreeBSD jails，v0.3.4 起加入 Apple container。
  - Windows 直接呼叫 Win32 API（ToolHelp32、PSAPI、Service Control Manager），不啟動 PowerShell、不依賴 WMI。
  - exit code 可供腳本判斷：0 正常、1 有警告、2 找不到、3 權限不足、4 輸入無效或比對不唯一、5 內部錯誤、6 找到但追不到啟動來源。
  - port 由 systemd socket activation、`docker-proxy` 等轉發程式持有時，仍能追到背後的 service 或容器。
- **使用方式**：`witr node` 查名稱、`witr --port 8080` 查誰佔用 port、`witr --pid 1234 --tree` 看樹狀祖先、`witr --port 8080 --json` 給腳本用、`witr` 直接進 TUI。

## 🎯 使用場景

- **適用情況**：
  - 線上事故排查：某個 port 被誰佔了、某個 process 是誰重啟的。
  - 排查 `/var/lib/dpkg/lock` 這類檔案鎖，取代 `lsof | grep`。
  - 接手來路不明的主機時，盤點服務並用 `--warnings` 掃一輪風險。
  - 讓 AI coding agent 處理「port 已被佔用」等狀況：README 提供可貼進 `AGENTS.md`、`CLAUDE.md` 的說明，另有官方 Claude Code plugin 與 agent skill。
- **目標用戶**：SRE、維運、後端工程師，以及常被殘留 dev server、殭屍 process 困擾的本機開發者。
- **實際應用**：`witr --port 5432` 直接看出 postgres 是哪個 supervisor 拉起來的；TUI 的 Locks 分頁按 `a` 切到「所有開啟的檔案」，再用 `/` 搜尋。

## ⚖️ 優劣分析

**優點**

- 「因果鏈」這個切入點填補了現有工具的空白，不是另一個 `htop`。
- 四個平台（Linux、macOS、Windows、FreeBSD）都有原生實作，README 附逐項的功能相容矩陣。
- 單一執行檔、零設定；套件管理器支援極廣，包括 Debian／Ubuntu 官方套件庫、Homebrew、MacPorts、conda、AUR、winget、Chocolatey、Scoop、npm、FreeBSD Ports、Guix 等。
- 輸出為事故現場設計：敘事式排版、排序固定，`--json` 與 exit code 適合自動化。

**限制**

- 版本仍在 0.x（最新 v0.3.4），輸出格式可能變動；自動化流程建議鎖版本並用 `--json`。
- 權限依賴明顯：Linux／FreeBSD 常要 sudo；macOS 受 SIP 限制，sudo 也拿不到部分系統 process；Windows 要以系統管理員執行才看得到其他使用者的 process。
- Windows 功能缺口：不支援檔案鎖、Locks 分頁、process 操作、tmux／screen 與排程偵測；環境變數只能部分讀取。
- 容器查詢需要對應的 runtime CLI 在 PATH 上。
- 來源判定與情境資訊都標明 best effort，屬於啟發式推斷。
- 套件管理器的版本可能落後 GitHub release，作者在 README 明講。

**替代方案**

- **`ps`、`pstree`、`ss`、`lsof`、`systemctl status`**：資訊都拿得到，但要自己跨工具關聯。
- **btop、htop**：偏即時資源監控，不推斷來源。
- **procs**：現代化的 `ps`，輸出好讀，但同樣不解釋來源（未實測）。
- **Process Explorer**：Windows 上資訊最完整，但只有 GUI、不跨平台。

## 🛠️ 項目支援

- **安裝方式**：
  - 建議用套件管理器：`brew install witr`、`sudo apt install witr`（Ubuntu 26.04 以上、Debian sid）、`winget install -e --id PranshuParmar.witr`、`conda install -c conda-forge witr`。
  - 官方安裝腳本（Unix 用 `install.sh`，Windows 用 `install.ps1`），或 `go install`。
  - 免安裝試用：`nix run github:pranshuparmar/witr`、`pixi exec witr`，或直接在官網的瀏覽器練習場操作。
  - 附 Bash、Zsh、Fish、PowerShell 補全與 man page。
- **文檔品質**：README 結構完整，含旗標清單、實際輸出範例、exit code 表、JSON 格式與逐平台功能相容矩陣，另有 `llms.txt` 給 AI agent 讀。以個人主導的專案來說相當紮實。
- **社群活躍度**：
  - 作者本人貢獻大多數提交；累計數十名貢獻者，最近一版有多位首次貢獻者。
  - 間隔幾週到幾個月發一版，open issue 少。
  - 有 CODE_OF_CONDUCT、CONTRIBUTING、SECURITY policy 與 GitHub Sponsors。
- **授權條款**：Apache-2.0，含專利授權條款，商用友善。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 因果鏈、多種查詢、TUI、警告都齊全；Windows 有功能缺口 |
| 易用性 | 5 | 單一執行檔、零設定，指令直覺，還有瀏覽器練習場 |
| 文檔品質 | 5 | 相容矩陣、範例、exit code、JSON 格式都有 |
| 社群活躍度 | 4 | 發版穩定、外部貢獻持續增加；核心集中在作者一人 |
| 長期前景 | 4 | 方向明確、打包生態廣；仍是 0.x 版本 |

- **推薦指數**：推薦。安裝成本近乎零、學習曲線平緩，解決的問題具體又常見，值得放進日常工具箱。保留一級的原因是仍在 0.x，而且 Windows 版功能不完整。
- **適合對象**：在 Linux、macOS 上處理正式環境事故的 SRE 與後端工程師；常要排查 port 佔用與殘留 process 的開發者。以 Windows 為主的環境要先確認缺少的功能是否影響使用。

## 🔗 參考來源

- [GitHub repo](https://github.com/pranshuparmar/witr)
- [README](https://github.com/pranshuparmar/witr#readme)
- [官方網站（瀏覽器練習場）](https://pranshuparmar.github.io/witr/)
- [v0.3.4 release notes](https://github.com/pranshuparmar/witr/releases/tag/v0.3.4)
- [功能相容矩陣](https://github.com/pranshuparmar/witr#81-feature-compatibility-matrix)
- [各套件庫版本（Repology）](https://repology.org/project/witr/versions)
- [作者的開發緣起文章](https://medium.com/@pranshu.parmar/witr-why-is-this-running-a9a97cbedd18)
