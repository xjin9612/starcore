---
title: BillionMail
summary: 自架的郵件伺服器加電子報與郵件行銷平台，一鍵安裝，但 2026 年中後維護停滯
discovered: 2026-06-14
repo: Billionmail/BillionMail
homepage: https://www.billionmail.com
tags: [golang, backend, self-hosted]
rating: 觀望
source: 其他
---
# BillionMail

## 📌 項目簡介

BillionMail 把郵件伺服器、電子報與郵件行銷放在同一套自架系統裡，由 aaPanel（寶塔面板的國際版）團隊推出，repo 原本放在 aaPanel 底下，後來移到 Billionmail 組織。它打包 Postfix、Dovecot、Rspamd 與 RoundCube webmail，再加上自己的管理後台，用來寄送電子報、行銷信與交易信，並追蹤送達、開信與點擊。主打不限寄送量、沒有月費、資料留在自己的主機上。

## ✨ 主要功能

- **核心特色**：
  - 郵件伺服器：收發信，內建 RoundCube webmail（路徑 `/roundcube/`）。
  - 網域設定：新增寄件網域、檢查 DNS 紀錄、自動申請免費 SSL；DKIM 可選 2048 或 1024 位元金鑰。
  - 行銷活動：撰寫或貼上信件內容，選擇名單與標籤，立即寄送或排程。
  - 名單管理：聯絡人群組、標籤與退訂處理。
  - 數據分析：寄送量、送達率、開信率、點擊率與退信原因；開信與點擊追蹤可在活動或全域層級關閉。
  - API 寄信：可透過 API 寄送，並指定聯絡人群組。
  - 信件範本：原始碼裡有以區塊（按鈕、欄位、分隔線等）組成的信件編輯器；官網只寫「撰寫或貼上信件」，是否支援拖拉操作未實測。
- **技術亮點**：後端用 Go，前端用 Vue；以 Docker Compose 編排 PostgreSQL、Redis、Rspamd、Dovecot、Postfix、RoundCube 與核心服務。
- **使用方式**：執行安裝腳本後，用 `bm` 管理指令查看預設登入資訊與 DNS 紀錄，到網頁後台設定網域與寄送活動。

## 🎯 使用場景

- **適用情況**：
  - 想自己寄送電子報或行銷信，不想依每月寄送量付費給 Mailchimp 這類 SaaS。
  - 想用一套系統同時處理公司信箱與行銷信。
  - 想先在 demo 站或測試主機上了解自架郵件行銷的整套流程。
- **目標用戶**：懂 Linux 與 DNS 的中小企業技術人員、獨立開發者。
- **實際應用**：在 VPS 上安裝 BillionMail，設定寄件網域的 SPF、DKIM、DMARC，匯入訂閱者名單後寄送電子報。

## ⚖️ 優劣分析

**優點**

- 安裝簡單：一行指令執行安裝腳本，或在 aaPanel 一鍵安裝。
- 郵件伺服器與行銷功能整合在一起，不用自己拼裝多個元件。
- 開源且沒有寄送量限制或月費。
- README 有簡體中文版，開發團隊來自中文圈。

**限制**

- 維護狀態：最後一次推送在 2026 年 6 月，最後一個 release 是 2025 年 12 月的 v4.9。社群仍在開 issue 與 PR，但查看最近 100 則 issue 留言，維護者最後一次回覆在 2026 年 4 月；最近幾個社群 PR 都還沒合併。
- 社群回報的問題尚未經維護者確認或修正，例如透過 API 指定群組寄信時沒有排除已退訂的聯絡人；在意法規遵循時要先自行確認。
- 自架寄信的共同難題：要正確設定 SPF、DKIM、DMARC 與反向 DNS，新 IP 需要時間累積信譽，不少 VPS 也封鎖 25 連接埠。
- README 的部分文字停在專案初期（例如「開發開始後歡迎貢獻」），安裝指令仍指向舊的 aaPanel 網址（GitHub 會轉址）。
- 文件主要在官網，內容偏向快速上手，進階設定說明少。

**替代方案**

- **Listmonk**：專注電子報與名單管理，搭配外部 SMTP 或寄信服務使用（未實測）。
- **Mautic**：功能完整的行銷自動化平台，學習成本較高（未實測）。
- **Mailu、Mail-in-a-Box**：只做郵件伺服器，沒有行銷活動功能（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 安裝腳本：`cd /opt && git clone https://github.com/aaPanel/BillionMail && cd BillionMail && bash install.sh`。
  - Docker：clone 後複製 `env_init` 為 `.env`，執行 `docker compose up -d`。
  - aaPanel：在面板的 Docker 頁面一鍵安裝。
  - 有線上 demo，帳號密碼寫在 README。
- **文檔品質**：README 涵蓋安裝與管理指令；官網有快速上手與支援頁面。進階設定與 API 說明少。
- **社群活躍度**：
  - 十多名貢獻者，主要由 aaPanel 團隊開發。
  - 有 Discord 社群；目前 issue 與 PR 缺少維護者回應，詳見上方「限制」。
- **授權條款**：AGPL-3.0（2025 年 3 月由 MIT 改為 AGPLv3）。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 郵件伺服器、名單、活動、統計與 API 都有 |
| 易用性 | 3 | 安裝簡單；DNS 與寄信信譽仍要自己處理 |
| 文檔品質 | 2 | 以快速上手為主，進階內容少 |
| 社群活躍度 | 2 | 社群仍在回報，維護者自 2026 年中後缺少回應 |
| 長期前景 | 2 | 維護停滯，是否恢復開發不確定 |

- **推薦指數**：觀望。功能組合有吸引力、安裝也簡單，但郵件伺服器需要持續的安全更新，目前維護停滯；恢復維護前不建議用在正式環境。
- **適合對象**：想研究自架郵件行銷整套架構的技術人員；正式使用前要能自行處理問題與更新。

## 🔗 參考來源

- [GitHub repo](https://github.com/Billionmail/BillionMail)
- [README](https://github.com/Billionmail/BillionMail#readme)
- [官方網站](https://www.billionmail.com)
- [v4.9 release notes](https://github.com/Billionmail/BillionMail/releases/tag/v4.9)
- [docker-compose.yml](https://github.com/Billionmail/BillionMail/blob/dev/docker-compose.yml)
- [授權檔案](https://github.com/Billionmail/BillionMail/blob/dev/LICENSE)
