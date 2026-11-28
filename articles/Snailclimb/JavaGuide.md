---
title: JavaGuide
summary: 簡體中文的 Java 後端面試與學習指南，涵蓋 Java、資料庫、分散式與系統設計
discovered: 2026-04-20
repo: Snailclimb/JavaGuide
homepage: https://javaguide.cn
tags: [java, learning, resources, stable, favorites]
rating: 推薦
source: 其他
---
# JavaGuide

## 📌 項目簡介

JavaGuide 是以 Java 後端面試為主軸的知識整理，從 2018 年維護到現在。內容從 Java 基礎、並行、JVM，延伸到計算機基礎、資料庫、分散式、高效能、高可用與系統設計，每個主題多半整理成「常見知識點與面試題」加上重點詳解。正文是簡體中文，用語是中國大陸的寫法；README 另有英文與日文版，但連到的文章仍是中文。建議在 javaguide.cn 線上閱讀。

## ✨ 主要功能

- **內容涵蓋**：
  - Java：基礎、集合（含 ArrayList、HashMap、ConcurrentHashMap 等原始碼分析）、IO 與 NIO、並行（鎖、CAS、JMM、執行緒池、AQS）、JVM，以及 Java 8 到 Java 25 的新特性概覽。
  - 計算機基礎：作業系統、網路、資料結構、演算法題。
  - 資料庫：MySQL、Redis、MongoDB；開發工具：Maven、Gradle、Docker、Git。
  - 系統設計：Spring 與 Spring Boot、MyBatis、安全、排程任務、即時訊息推送。
  - 分散式、高效能、高可用：RPC、ZooKeeper、分散式 ID 與鎖與交易、負載平衡、訊息佇列、限流、熔斷、異地多活。
  - 面試準備：後端面試通關計畫、Java 學習路線、履歷與專案經驗寫法。
- **組織方式**：每個主題先放「知識點與面試題總結」，再放單點詳解；README 用「必看」標出重點篇章。AI 應用開發的內容拆到另一個 repo（AIGuide），也收在同一個網站上。
- **使用方式**：照 README 或網站目錄挑主題讀；準備面試時從「Java 後端面試通關計畫」開始。

## 🎯 使用場景

- **適用情況**：
  - 準備 Java 後端面試，要一份涵蓋常考範圍的複習清單。
  - 工作後查漏補缺，例如快速複習 JVM 記憶體區域或交易隔離等級。
  - 自學 Java 後端，需要一條學習路線。
- **目標用戶**：準備 Java 後端面試的求職者、在職的 Java 開發者、能讀簡體中文的自學者。
- **實際應用**：面試前一到兩個月，依通關計畫逐章複習，搭配題目練習。

## ⚖️ 優劣分析

**優點**

- 涵蓋範圍廣，Java 後端面試常見主題大多有對應篇章。
- 「知識點與面試題」的寫法直接對應面試，複習效率高。
- 持續更新：新特性寫到 Java 25，也加入 AI 應用開發的內容。
- 線上網站有目錄與搜尋，閱讀體驗比直接看 GitHub 好。

**限制**

- 正文是簡體中文，術語與台灣用法不同（例如「線程」「並發」「緩存」），台灣讀者要稍微適應。
- 不是全部免費：Netty、Elasticsearch 面試題與《Java 面試指北》等專欄是作者「知識星球」的付費內容，開源版只放入口。
- 以面試為導向，偏重概念與問答；動手實作的專案要另外找。
- 主要由作者一人主筆，部分篇章仍標示待完成（例如 JVM 參數總結）。

**替代方案**

- **Java 官方文件與教學**：權威但不針對面試。
- **牛客網、LeetCode**：題庫與刷題平台，和本指南的知識整理互補（未實測）。

## 🛠️ 項目支援

- **安裝方式**：不需安裝，到 javaguide.cn 線上閱讀；網站用 VuePress 從 repo 的 `docs` 目錄建置。網站另提供 PDF 版，透過作者的微信公眾號取得。
- **文檔品質**：目錄清楚，每篇有明確主題；內容是作者整理與改寫，README 聲明除了標明轉載的文章外皆為原創。
- **社群活躍度**：
  - 數百名貢獻者，repo 幾乎每天都有提交；沒有 GitHub release。
  - 開啟了 GitHub Discussions；同步鏡像在 Gitee。
- **授權條款**：Apache-2.0。README 另要求轉載時在文首註明出處。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | Java 後端面試範圍幾乎都有涵蓋 |
| 易用性 | 4 | 網站好讀；簡體中文與大陸用語需要適應 |
| 文檔品質 | 4 | 結構清楚、重點明確；部分篇章待完成，進階內容放在付費專欄 |
| 社群活躍度 | 4 | 更新頻繁、貢獻者多，但主要靠作者一人主筆 |
| 長期前景 | 4 | 維護八年且有付費專欄支撐；依賴單一作者 |

- **推薦指數**：推薦。中文的 Java 後端面試資料裡涵蓋最廣的之一，複習效率高；部分內容要付費，實作能力要另外補。
- **適合對象**：能讀簡體中文、準備 Java 後端面試或想系統複習後端知識的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/Snailclimb/JavaGuide)
- [README](https://github.com/Snailclimb/JavaGuide#readme)
- [官方網站](https://javaguide.cn)
- [Java 後端面試通關計畫](https://javaguide.cn/interview-preparation/backend-interview-plan.html)
- [知識星球專欄說明](https://github.com/Snailclimb/JavaGuide/blob/main/docs/zhuanlan/README.md)
- [Netty 面試題頁面（付費內容入口）](https://github.com/Snailclimb/JavaGuide/blob/main/docs/system-design/framework/netty.md)
- [AIGuide repo](https://github.com/Snailclimb/AIGuide)
