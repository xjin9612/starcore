---
title: free-for-dev
summary: 社群維護的 SaaS、PaaS、IaaS 免費方案清單，分類列出各服務的免費額度
discovered: 2026-08-10
repo: ripienaar/free-for-dev
homepage: https://free-for.dev
tags: [multi-lang, resources, learning, stable, favorites]
rating: 推薦
source: 其他
---
# free-for-dev

## 📌 項目簡介

free-for-dev 是一份清單，收錄提供「開發者免費方案」的線上服務，從雲端主機、資料庫、CI/CD 到監控、Email、驗證服務都有。它解決的問題是：免費方案散落在各家官網，條件又各不相同，一個個查很花時間。清單從 2015 年開始，由 ripienaar 維護，靠上千人的 PR 持續增修。收錄範圍以基礎架構開發者（系統管理員、DevOps）用得到的服務為主。

## ✨ 主要功能

- **內容涵蓋**：
  - 57 個分類、一千多筆服務。
  - 主要雲端供應商的永久免費額度：Google Cloud、AWS、Azure、Oracle Cloud、IBM Cloud、Cloudflare、Zoho。
  - 開發流程：原始碼託管、CI/CD、測試、程式碼品質、Artifact Repos、IDE 與線上編輯器。
  - 執行環境：PaaS、IaaS、BaaS、Web Hosting、託管資料服務、DNS、網域、CDN 與防護、Tunneling。
  - 維運：監控、日誌管理、錯誤追蹤、Security and PKI、身分驗證與使用者管理。
  - 其他：Email、表單、搜尋、生成式 AI、翻譯管理、付款整合、團隊協作、遠端桌面等。
- **組織方式**：
  - 依分類分節，每筆是「服務名稱連結 + 一句免費額度說明」，例如每月多少請求、多少儲存空間。
  - 收錄標準寫在 README：只收線上服務，不收自架軟體；必須是免費方案而非試用；有期限的免費方案至少要一年；只把 TLS 放在付費方案的服務不收。
- **使用方式**：到 free-for.dev 用搜尋找服務類型，或在 GitHub 的 README 依目錄跳到分類。

## 🎯 使用場景

- **適用情況**：
  - 個人專案或原型要上線，想找零成本的主機、資料庫與網域。
  - 開源專案要找免費的 CI、監控或錯誤追蹤服務。
  - 比較同類服務的免費額度，挑最適合的一家。
- **目標用戶**：獨立開發者、新創團隊、開源維護者、學生、DevOps 工程師。
- **實際應用**：做 side project 時，從 PaaS、Managed Data Services、Email 三個分類各挑一家，組出完全免費的部署組合。

## ⚖️ 優劣分析

**優點**

- 涵蓋範圍廣，開發與維運常見的服務類型大多有對應分類。
- 每筆都寫出具體額度，不用點進官網就能初步比較。
- 收錄標準明確，排除只有短期試用的服務。
- 更新頻繁，幾乎每天都有 PR 合併。
- 有官網 free-for.dev，可以全文搜尋。

**限制**

- 資訊量大，整份清單是一頁很長的文件，第一次看要花時間。
- 免費方案隨時可能變動或取消；條目沒有標示最後確認日期，使用前要到官網確認（推論）。
- 每筆只有一句說明，沒有評價或推薦，選哪家要自己判斷。
- 以國際服務為主，針對台灣或亞洲地區的服務很少（推論）。
- 不收自架軟體；想找可自架的替代品要看 awesome-selfhosted 這類清單。

**替代方案**

- **各服務的官方價格頁**：最準確，但要一家家查。
- **awesome-selfhosted**：可自架的開源軟體清單，和本清單互補（未實測）。

## 🛠️ 項目支援

- **安裝方式**：不需安裝。官網 free-for.dev 用 docsify 在瀏覽器即時渲染 README，內建搜尋；也可以直接讀 GitHub 上的 README。
- **文檔品質**：README 開頭寫清楚收錄範圍與標準；`CONTRIBUTING.md` 列出不收的服務類型，並要求新投稿照 PR 範本填寫。
- **社群活躍度**：
  - 上千名貢獻者，幾乎每天都有 PR 合併。
  - 維護者對投稿把關嚴格：不照範本的新投稿直接關閉；明顯由 AI 產生的修改也不接受。
- **授權條款**：repo 沒有 LICENSE 檔，README 也沒有授權聲明，GitHub 偵測不到授權。依著作權預設，未經授權不能任意轉載或改作（推論）。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 57 個分類、一千多筆服務，涵蓋開發與維運常見需求 |
| 易用性 | 4 | 官網可搜尋；整份清單很長，要花時間找 |
| 文檔品質 | 4 | 收錄標準清楚，每筆有具體額度；條目沒有確認日期 |
| 社群活躍度 | 5 | 貢獻者多，PR 幾乎每天合併 |
| 長期前景 | 5 | 維護超過十年，社群投稿穩定 |

- **推薦指數**：推薦。找免費雲端服務時最值得先查的清單；額度會變，決定前仍要到官網確認。
- **適合對象**：預算有限、想用免費方案架設專案的獨立開發者、學生與開源維護者。

## 🔗 參考來源

- [GitHub repo](https://github.com/ripienaar/free-for-dev)
- [README](https://github.com/ripienaar/free-for-dev#readme)
- [官方網站](https://free-for.dev)
- [CONTRIBUTING.md](https://github.com/ripienaar/free-for-dev/blob/master/CONTRIBUTING.md)
