---
title: freeCodeCamp
summary: 非營利的免費程式學習平台，瀏覽器內互動練習，完成專案與考試可取得免費證書
discovered: 2026-04-06
repo: freeCodeCamp/freeCodeCamp
homepage: https://www.freecodecamp.org
tags: [javascript, learning, resources, stable, favorites]
rating: 推薦
source: 其他
---
# freeCodeCamp

## 📌 項目簡介

freeCodeCamp.org 是免費、自訂進度的程式學習平台，由靠捐款運作的美國 501(c)(3) 慈善機構經營。學習者在瀏覽器裡寫程式、通過自動測試，完成必要專案與考試後取得免費證書。README 說社群已幫助超過 10 萬人找到第一份開發者工作。這個 repo 是平台本身的原始碼加上全部課程內容，也就是 freecodecamp.org 實際執行的程式。對讀者來說，價值在學習網站；repo 主要給想貢獻程式或課程的人。

## ✨ 主要功能

- **內容涵蓋**：
  - Full-Stack Developer 課程由六張證書組成：Responsive Web Design、JavaScript、Front-End Development Libraries、Python、Relational Databases、Back-End Development and APIs。
  - 語言證書（Beta）：給開發者的 A2、B1 英文，以及 A1 職場西班牙文、A1 職場中文。
  - 面試準備：Coding Interview Prep、Project Euler、Rosetta Code，以及整合進平台的 The Odin Project（freeCodeCamp Remix）。
  - 另有與 Microsoft 合作的 Foundational C# 證書。
- **組織方式**：
  - 每張證書由互動課程、workshop、lab、複習與測驗組成，完成 5 個必要專案後才能參加考試，通過考試才能領證書。
  - 證書有個人專屬的驗證連結，可以放在履歷或 LinkedIn。抓到抄襲時會撤銷證書並停權。
  - 課程之外，還有論壇、Discord、YouTube 頻道與技術文章站 freeCodeCamp News。
- **使用方式**：註冊帳號後直接在網站上學，不需要安裝任何東西。

## 🎯 使用場景

- **適用情況**：
  - 從零開始學網頁開發，想要一條有順序、有作業、有檢核的路線。
  - 轉職或自學，需要可驗證的完成紀錄。
  - 學過語法但缺專案經驗，想用必要專案練手。
- **目標用戶**：程式初學者、轉職者、想補課外學習的學生。
- **實際應用**：照 Full-Stack Developer 課程依序完成六張證書；卡關時到論壇發問。

## ⚖️ 優劣分析

**優點**

- 全部免費，證書也免費，沒有付費解鎖的內容。
- 在瀏覽器裡寫程式並即時跑測試，入門門檻低。
- 專案加考試的設計，比只看影片更能確認有沒有學會。
- 社群大，論壇提問通常幾小時內有回應（README 的說法）。
- 非營利機構經營，從 2014 年持續到現在。

**限制**

- 主要內容是英文。網站有多種語言版本，repo 內也有繁體中文語系檔，但各語言的翻譯完整度未逐一確認。
- 證書是 freeCodeCamp 自己發的，不是業界或學術認證；求職時仍要靠作品說話（推論）。
- 課程以入門到中階為主，進階主題（系統設計、雲端架構等）不在證書範圍內，要搭配其他資源。
- 瀏覽器內的練習環境和實際開發環境不同；本機工具鏈、部署要另外學（推論）。

**替代方案**

- **The Odin Project**：專案導向，要求在本機建開發環境，較貼近實務（未實測）。
- **Codecademy**：互動式課程，進階內容與證書要付費（未實測）。
- **MDN Web Docs**：網頁技術的權威文件，適合查資料，不是課程。

## 🛠️ 項目支援

- **安裝方式**：
  - 學習者不需安裝，直接用網站。
  - repo 是 pnpm monorepo：前端是 Gatsby（React），API 是 Fastify 加 Prisma，課程內容放在 `curriculum` 目錄。想在本機跑起來，照 contribute.freecodecamp.org 的貢獻指南操作。
- **文檔品質**：學習者的說明直接在課程裡；貢獻者文件集中在 contribute.freecodecamp.org，涵蓋本機環境、課程編寫與安全通報。
- **社群活躍度**：
  - 上千名志工貢獻者，repo 幾乎每天都有提交；沒有 GitHub release，網站持續部署。
  - 回報 bug 前，README 要求先讀論壇上的回報說明，確認是新問題再開 issue。
- **授權條款**：分成兩部分。程式碼是 BSD-3-Clause；`curriculum` 目錄裡的學習資源版權屬於 freeCodeCamp.org，不是開放授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 網頁全端與 Python 涵蓋完整；進階主題要另找資源 |
| 易用性 | 5 | 瀏覽器內即寫即測，不用安裝 |
| 文檔品質 | 4 | 課程有測驗與專案檢核；貢獻文件集中且完整 |
| 社群活躍度 | 5 | 論壇、Discord 活躍，repo 幾乎每天更新 |
| 長期前景 | 5 | 非營利機構經營十多年，課程持續改版 |

- **推薦指數**：推薦。免費、自訂進度、附專案與證書的程式課程裡，它是最完整的選擇，初學者可以從這裡開始；內容偏入門、以英文為主，證書也不是業界認證，所以不列為必備。
- **適合對象**：想從零學網頁開發的初學者與轉職者，尤其是需要明確路線和檢核點的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/freeCodeCamp/freeCodeCamp)
- [README](https://github.com/freeCodeCamp/freeCodeCamp#readme)
- [官方網站](https://www.freecodecamp.org)
- [Full-Stack Developer 課程](https://www.freecodecamp.org/learn/full-stack-developer-v9/)
- [貢獻指南](https://contribute.freecodecamp.org)
- [授權（LICENSE.md）](https://github.com/freeCodeCamp/freeCodeCamp/blob/main/LICENSE.md)
- [Academic Honesty Policy](https://www.freecodecamp.org/news/academic-honesty-policy/)
