---
title: Developer Roadmap
summary: roadmap.sh 的路線圖內容，提供前端、後端、DevOps、AI 等職涯與技能的互動式學習路線
discovered: 2026-05-18
repo: nilbuild/developer-roadmap
homepage: https://roadmap.sh
tags: [multi-lang, learning, resources, stable, favorites]
rating: 推薦
source: 其他
---
# Developer Roadmap

## 📌 項目簡介

Developer Roadmap 是 roadmap.sh 背後的內容 repo，由 Kamran Ahmed 在 2017 年建立。roadmap.sh 把「要成為某種開發者該學什麼」畫成互動式路線圖，點擊節點就能看到該主題的說明與推薦資源。它解決的問題是方向感：初學者不知道先學什麼，在職者不知道還缺什麼。作者的 GitHub 帳號已從 kamranahmedse 改名為 nilbuild，舊網址會自動轉到新位置。

## ✨ 主要功能

- **內容涵蓋**：
  - 九十多份路線圖，分成依職位與依技能兩類。職位如前端、後端、DevOps、全端、AI Engineer、資料工程、QA、工程經理；技能如 JavaScript、Python、Go、Rust、SQL、Docker、Kubernetes、系統設計。
  - 也有 AI 開發工具的路線圖，例如 Claude Code、Codex、Cursor、Vibe Coding。
  - 另有 Best Practices（前後端效能、Code Review、API 安全、AWS）與 Questions（JavaScript、React、Node.js 等面試題）。
  - 網站還有專案題目、技術文章與課程。
- **組織方式**：
  - 每份路線圖是一張節點圖，節點依建議的學習順序排列，並用顏色標示作者推薦、替代選項等（未實測）。
  - 每個節點對應 repo 裡的一個 markdown 檔：一段主題說明，加上標示類型（官方文件、文章、影片、書籍）的推薦連結。
  - 部分路線圖附「初學者版」，只保留入門所需的節點。
- **使用方式**：到 roadmap.sh 選路線圖，從頭依序點節點閱讀，再到推薦連結深入學習。登入後可標記學習進度（依網站的註冊引導推論，未實測）。

## 🎯 使用場景

- **適用情況**：
  - 剛入門，不知道某個職位要學哪些東西、先後順序如何。
  - 轉換技術方向，例如前端轉後端，想快速看清差距。
  - 面試或升遷前，用路線圖盤點自己的技能缺口。
- **目標用戶**：程式初學者、轉職者、想規劃學習方向的在職開發者。
- **實際應用**：用 Backend Roadmap 列出要補的主題，每個主題從節點裡的官方文件連結開始讀。

## ⚖️ 優劣分析

**優點**

- 路線圖視覺化，一眼看出範圍與學習順序。
- 路線圖種類多，主流職位與技術大多有對應。
- 每個節點都有簡短說明與分類過的推薦資源，比單純的書單好用。
- 社群持續修正內容；PR 合併後自動同步到網站。

**限制**

- 只指方向，不教內容：節點說明很短，真正的學習要靠外部資源。
- 有些路線圖節點非常多，初學者容易被份量嚇到；初學者版只涵蓋部分路線圖。
- 內容以英文為主。
- 授權限制多：內容只准個人使用，不能轉貼或改作；它不是開放授權的教材。
- 網站有付費的 Roadmap Pro。路線圖本身免費，AI 對話、AI 課程等功能在免費方案只有一次性的少量額度。

**替代方案**

- **freeCodeCamp**：有完整課程與證書，路線固定，適合要人帶著走的初學者。
- **The Odin Project**：網頁開發的專案導向課程（未實測）。
- **各技術的官方文件**：學到特定主題時，仍以官方文件為準。

## 🛠️ 項目支援

- **安裝方式**：不需安裝，直接使用 roadmap.sh。repo 現在只放路線圖的內容檔，路徑是 `roadmaps/<路線圖>/content/<主題>@<節點 id>.md`；網站程式碼不在這個 repo。
- **文檔品質**：README 說明內容檔的結構；`contributing.md` 說明如何修改節點內容、新增路線圖。
- **社群活躍度**：
  - 上千名貢獻者，repo 幾乎每天都有提交。
  - GitHub release 只有 2023 年的 4.0，內容更新不走 release。
- **授權條款**：自訂授權，GitHub 顯示為 NOASSERTION（無法對應到標準授權）。條文規定：所有文字與圖片受著作權保護，只限個人使用；可以分享 repo 或 roadmap.sh 的連結，但把內容拿出去刊登（部落格、文章、電子報等）要先取得作者同意。為了貢獻而在 GitHub 上建立的 fork 不受此限。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 九十多份路線圖，主流職位與技術大多涵蓋 |
| 易用性 | 5 | 互動式節點圖直觀，點開就有說明與資源 |
| 文檔品質 | 4 | 節點說明簡短但準確，深度要靠外部連結 |
| 社群活躍度 | 5 | 貢獻者多，內容持續更新並追上新技術 |
| 長期前景 | 4 | 維護多年且有付費方案支撐；授權限制內容的再利用 |

- **推薦指數**：推薦。規劃學習方向時最直觀的工具之一，幾乎每種開發者都能找到對應路線圖；但它只負責指路，也不是開放授權的內容。
- **適合對象**：不確定該學什麼、想先看清全貌再動手的初學者與轉職者，以及想盤點技能缺口的在職開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/nilbuild/developer-roadmap)
- [README](https://github.com/nilbuild/developer-roadmap#readme)
- [官方網站](https://roadmap.sh)
- [授權條文](https://github.com/nilbuild/developer-roadmap/blob/master/license)
- [貢獻說明](https://github.com/nilbuild/developer-roadmap/blob/master/contributing.md)
- [Roadmap Pro 方案](https://roadmap.sh/premium)
- [Backend 路線圖節點範例（ACID）](https://github.com/nilbuild/developer-roadmap/blob/master/roadmaps/backend/content/acid%40qSAdfaGUfn8mtmDjHJi3z.md)
