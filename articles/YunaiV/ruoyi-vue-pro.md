---
title: RuoYi-Vue-Pro
summary: Spring Boot 加 Vue 的中文後台管理框架，內建權限、多租戶、工作流與商城、ERP 等業務模組
discovered: 2026-04-16
repo: YunaiV/ruoyi-vue-pro
homepage: https://doc.iocoder.cn
tags: [java, vue, fullstack, template, stable]
rating: 可參考
source: 其他
---
# RuoYi-Vue-Pro

## 📌 項目簡介

RuoYi-Vue-Pro（又稱「芋道」）是以 Spring Boot 與 Vue 開發的後台管理系統框架，從 RuoYi-Vue 改寫而來，重構後端並重做前端介面。它把企業後台常見的使用者、權限、多租戶、工作流、支付等功能做成模組，另附商城、CRM、ERP、MES、IoT、AI 大模型等業務系統，讓團隊從一套完整的骨架開始開發。專案以中國大陸市場為主：整合微信、支付寶、釘釘，並支援達夢、人大金倉等國產資料庫與中介軟體（信創）。

## ✨ 主要功能

- **核心特色**：
  - 必選模組：系統功能（使用者、角色、選單、部門、租戶、SSO 等）與基礎設施（程式碼產生器、檔案、排程、監控等）。
  - 可選模組：Flowable 工作流、支付、報表與大屏、會員中心。
  - 業務系統：商城、ERP、WMS、CRM、MES、HRM、FMS、PMS、OA、IM、AI 大模型、IoT、微信公眾號。
  - RBAC 權限可細到按鈕層級，另有資料權限與 SaaS 多租戶。
  - 程式碼產生器可依資料表一鍵產生 Java、Vue 程式碼、SQL 與 API 文件，支援單表、樹表、主子表。
- **技術亮點**：
  - 後端是 Spring Boot 多模組架構，搭配 MyBatis Plus、Redis、Redisson、Spring Security。
  - 分三個分支：`master`（JDK 8 + Spring Boot 2.7）、`master-jdk17`（JDK 17/21 + Spring Boot 3.5）、`master-jdk25`（JDK 25 + Spring Boot 4.x）。
  - 管理後台有 Vue 3（element-plus、vben）與 Vue 2 三套；行動端用 uni-app，可輸出 App、小程式與 H5。
  - 資料庫支援 MySQL、PostgreSQL、Oracle、SQL Server 等，以及多種國產資料庫。
- **使用方式**：匯入 `sql` 目錄的初始化腳本、啟動 Redis，用 Maven 建置後執行 `YudaoServerApplication`。預設只啟動系統與基礎設施模組，其他模組要手動開啟並匯入對應的 SQL。

## 🎯 使用場景

- **適用情況**：
  - 要在中國大陸上線的企業後台，需要微信、支付寶、國產資料庫整合。
  - 接案或內部系統，想用現成的權限與多租戶骨架，專心寫業務。
  - 想研究一個大型 Spring Boot 多模組專案怎麼切模組。
- **目標用戶**：熟悉 Spring Boot 的 Java 團隊、外包與接案團隊、中小企業的內部系統開發者。
- **實際應用**：以精簡版為基礎開發內部管理系統；直接啟用商城或 CRM 模組做客製化。

## ⚖️ 優劣分析

**優點**

- 功能涵蓋極廣，從後台骨架到完整的業務系統都有。
- 程式碼全部放在 repo，採 MIT 授權。
- 更新頻繁：每月發布一次版本，三個 JDK 分支同步發布。
- 提供精簡版 yudao-boot-mini，只含系統與基礎設施，適合不需要業務模組的專案。

**限制**

- 部分文件、影片與 SQL 要加入付費的「芋道星球」（知識星球社群）才能取得：
  - 系統與基礎設施的 SQL 在 repo 裡；工作流、商城等業務模組的 SQL 要從文件頁的外部連結下載，頁面註明「該 SQL 仅芋道星球成员可使用和商用」。
  - 影片教學的連結指向知識星球。
  - 官方頁面沒有寫加入費用；社群討論提到約每年人民幣 199 元（未查證）。
- 因此 README 的「全部開源、100% 免費使用」只適用於程式碼本身；要正式使用業務模組，實際上要付費入會。
- 專案龐大，模組多，學習成本高；不熟 Spring 生態的人不易上手。
- 文件、社群與介面都是簡體中文，整合的第三方服務也以中國大陸為主。
- README 的連結多指向 Gitee，主要開發與討論在 Gitee 進行（推論）。

**替代方案**

- **RuoYi-Vue**：本專案的起點，功能較少，結構較簡單，同樣是 MIT（未實測）。
- **JeecgBoot**：主打低程式碼與線上表單設計，Apache-2.0（未實測）。
- **pig**：Spring Cloud 微服務架構的權限管理系統，Apache-2.0；多租戶、工作流、支付等模組只在商業版 PigX（未實測）。
- **yudao-cloud**：同作者的 Spring Cloud 微服務版本，功能與本專案對應。

## 🛠️ 項目支援

- **安裝方式**：
  - 原始碼：clone 後匯入 SQL、啟動 MySQL 與 Redis，以 Maven 建置（`mvn clean install package -Dmaven.test.skip=true`）並啟動。
  - 部署：官方文件有 Linux、Docker Compose、Kubernetes、Jenkins 部署說明，repo 的 `script` 目錄附有對應腳本。
  - 線上演示站有三套管理後台可試用。
- **文檔品質**：文件站 doc.iocoder.cn 章節完整，涵蓋每個業務模組的開啟方式與部署。部分內容與業務模組 SQL 要星球成員才能取得，見上方限制。
- **社群活躍度**：
  - 數百名貢獻者，最近一個月內有正式版發布。
  - 問題回報走 GitHub 或 Gitee Issues；另有使用者群組。
  - 作者團隊也承接外包專案。
- **授權條款**：程式碼是 MIT。業務模組的 SQL 另有「仅芋道星球成员可使用和商用」的條款，與 MIT 的關係不確定，商用前建議自行確認。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 從後台骨架到 ERP、商城、IoT 都有 |
| 易用性 | 3 | 啟動步驟清楚，但專案龐大，業務模組要另外開啟與取得 SQL |
| 文檔品質 | 3 | 章節完整，但部分內容與 SQL 需付費加入星球 |
| 社群活躍度 | 5 | 每月發版，中文社群大 |
| 長期前景 | 4 | 維護穩定且持續擴充；付費社群是主要營運方式 |

- **推薦指數**：可參考。功能是同類中文後台框架裡最全面的之一，但業務模組的 SQL 與部分文件需要付費入會，「完全開源免費」只對核心骨架成立。只需要權限與多租戶骨架時值得一試；要用業務模組，先把星球費用與授權條款算進成本。
- **適合對象**：以中國大陸市場為主、熟悉 Spring Boot 的 Java 團隊，以及想快速搭建後台的接案團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/YunaiV/ruoyi-vue-pro)
- [README](https://github.com/YunaiV/ruoyi-vue-pro#readme)
- [官方文件](https://doc.iocoder.cn)
- [快速啟動](https://doc.iocoder.cn/quick-start/)
- [工作流功能開啟（SQL 下載條款）](https://doc.iocoder.cn/bpm/)
- [商城功能開啟（SQL 下載條款）](https://doc.iocoder.cn/mall/build/)
- [影片教學](https://doc.iocoder.cn/video/)
- [Releases（每月三個 JDK 分支各一版）](https://github.com/YunaiV/ruoyi-vue-pro/releases)
- [V2EX 討論：部分模組 SQL 需加入知識星球](https://www.v2ex.com/t/1038691)
