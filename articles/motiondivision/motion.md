---
title: Motion
summary: React、JavaScript 與 Vue 的動畫函式庫，前身是 Framer Motion，支援手勢、版面與捲動動畫
discovered: 2026-11-28
repo: motiondivision/motion
homepage: https://motion.dev
tags: [react, typescript, frontend, stable, production]
rating: 必備
source: 社群
---
# Motion

## 📌 項目簡介

Motion 是網頁動畫函式庫，提供 React、原生 JavaScript 與 Vue 三種用法。它的前身是 Framer Motion；2024 年 11 月，作者 Matt Perry 在 Framer 的支持下把專案獨立出來，改名 Motion 並加入原生 JavaScript API。核心函式庫以 MIT 授權免費使用。官方另外販售付費的 Motion+，內容是進階元件、範例原始碼與 AI 工具。

## ✨ 主要功能

- **核心特色**：
  - 宣告式元件：React 用 `motion.div` 這類元件加上 `animate` 屬性就能做動畫。
  - 版面動畫：加上 `layout` 屬性，元素的尺寸、位置與排序變化會自動補間。
  - 離場動畫：`AnimatePresence` 讓元素從 DOM 移除前先播放動畫。
  - 手勢：hover、tap、focus、drag；近期版本加入多指縮放旋轉（pinch）與長按、連按。
  - 捲動動畫：`whileInView` 做進入視窗時觸發的動畫，`useScroll` 做跟著捲動進度變化的動畫。
  - 彈簧（spring）、時間軸與關鍵影格。
- **技術亮點**：
  - 以 TypeScript 撰寫，可 tree shaking。
  - README 稱「hybrid engine」：結合 JavaScript 與瀏覽器原生 API，可硬體加速的屬性（`x`、`y`、`opacity`、`transform`）自動加速。宣稱的 120fps 未實測。
  - 官方文件的 bundle 大小：React 的 `motion` 元件約 43kb；改用 `m` 加 `LazyMotion` 時初始渲染略多於 5kb；原生 JavaScript 的 mini 版 `animate()` 為 3.2kb。文件沒有逐項註明是否為 gzip 後的大小。
- **使用方式**：
  - React：`import { motion } from "motion/react"`，在元件上寫 `animate`、`whileHover`、`exit` 等屬性。
  - 原生 JavaScript：`import { animate } from "motion"`，以選擇器或元素為目標呼叫 `animate()`。
  - Vue：安裝 `motion-v`，用法與 React 版的元件類似。

## 🎯 使用場景

- **適用情況**：
  - React 專案需要轉場、離場、列表重排這類與元件狀態連動的動畫。
  - 需要拖曳、手勢或跟著捲動變化的互動效果。
  - 不用 React 的網站想要輕量的 `animate()`，可只引入 mini 版。
- **目標用戶**：前端工程師、做產品介面與行銷頁的團隊、使用 Next.js 等 React 框架的開發者。
- **實際應用**：README 寫明 Framer 建置的網站都以 Motion 驅動動畫，Cursor 官網首頁也使用 Motion。

## ⚖️ 優劣分析

**優點**

- React 整合最直接：動畫寫成元件屬性，與狀態、條件渲染自然搭配。
- 版面動畫與離場動畫是內建功能，自己實作的成本高。
- 核心函式庫 MIT 授權，商業使用沒有限制。
- 發版頻繁：CHANGELOG 顯示 2026 年 11 月內就有多個版本。

**限制**

- 完整的 `motion` 元件約 43kb，對 bundle 敏感的專案要改用 `LazyMotion` 或 mini 版。
- 免費與付費的界線：
  - 免費（MIT）：核心函式庫、基本範例、官方文件、文件搜尋的 MCP server、`/motion` agent skill、Motion Studio 視覺編輯器。
  - 付費（Motion+）：Carousel、Ticker、Cursor、AnimateNumber、Typewriter、ScrambleText 等進階 API，Motion UI 動畫區塊，多數範例原始碼與教學，AI Kit 的進階功能，以及 Studio 由本機 agent 套用動畫的功能。
  - Motion+ 官網 FAQ 寫明多數付費 API 與範例也是 MIT 授權，取得後可用於商業專案；FX 等少數 API 改用 Motion+ Licence，原始碼不得再散布或移植。
  - 計價：個人一次性付費、終身更新（撰寫時官網標價 399 美元）；兩人以上的團隊改為按人頭年費。
- 官方範例多數放在 Motion+ 裡，只用免費版時，進階效果要自己摸索。
- Vue 版是另一個 repo（`motiondivision/motion-vue`），與 React 版的功能是否完全一致，官方文件沒有說明，不確定。

**替代方案**

- **GSAP**：功能最廣的老牌動畫函式庫，ScrollTrigger 等外掛完整。現屬 Webflow，2025 年 4 月 30 日起改用免費的「Standard No Charge」授權，SplitText、MorphSVG 等原本付費的外掛也免費、可商用；但禁止用來打造與 Webflow 視覺動畫功能競爭的工具。這是自訂授權，不是 MIT 這類開源授權。
- **anime.js**：框架無關的 JavaScript 動畫引擎，MIT 授權，v4 改為模組化 API；React 要自己用 `useEffect` 搭配 `createScope` 管理生命週期。
- **React Spring**：以彈簧物理為核心的 React 動畫函式庫，MIT 授權；撰寫時 v11 仍在 beta（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - React 與原生 JavaScript：`npm install motion`。
  - Vue：`npm install motion-v`。
  - CDN：jsDelivr 提供 ES module 與全域變數兩種載入方式，官方建議把 `latest` 換成固定版本。
  - 從 Framer Motion 遷移：README 指示把 `framer-motion` 的 import 改成 `motion/react`。
- **文檔品質**：motion.dev 有 React、JavaScript、Vue 三套文件，並提供 llms.txt 與免帳號的 MCP server 給 AI 工具查詢。部分 API 的頁面標示為 Motion+ 付費功能。
- **社群活躍度**：
  - 一百多名貢獻者，主 repo 最近幾天內仍有提交。
  - GitHub 上沒有發布 Releases，版本記錄在 `CHANGELOG.md` 與 git tag；撰寫時最新為 14.14.0（2026-11-13）。
  - Vue 版最新為 v2.13.0（2026-11-18）。
  - 有 Framer、Cursor、Figma 等合作夥伴與多家企業贊助。
- **授權條款**：MIT（核心函式庫與 Vue 版）；Motion+ 的部分 API 適用 Motion+ Licence。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 元件動畫、版面、離場、手勢、捲動、彈簧都內建 |
| 易用性 | 5 | React 用屬性就能寫動畫，入門成本低 |
| 文檔品質 | 4 | 三個平台都有完整文件；大量範例與教學要付費 |
| 社群活躍度 | 5 | 發版頻繁，貢獻者與贊助商多 |
| 長期前景 | 5 | 有 Motion+ 營收與企業贊助支撐，持續加新功能 |

- **推薦指數**：必備。React 專案要做介面動畫時，Motion 是整合最自然、功能最完整的選擇，可以直接導入。免費的 MIT 核心已涵蓋多數需求；要用 Carousel、Ticker 等現成元件或完整範例時，再評估是否購買 Motion+。
- **適合對象**：React 前端工程師，以及想在原生 JavaScript 或 Vue 專案使用同一套動畫 API 的團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/motiondivision/motion)
- [README](https://github.com/motiondivision/motion#readme)
- [CHANGELOG](https://github.com/motiondivision/motion/blob/main/CHANGELOG.md)
- [官方網站](https://motion.dev)
- [Framer Motion 獨立並改名 Motion 的公告](https://motion.dev/blog/framer-motion-is-now-independent-introducing-motion)
- [Motion for React 文件](https://motion.dev/docs/react)
- [JavaScript 快速入門](https://motion.dev/docs/quick-start)
- [Motion for Vue 文件](https://motion.dev/docs/vue)
- [減少 bundle 大小](https://motion.dev/docs/react-reduce-bundle-size)
- [Motion+](https://motion.dev/plus)
- [Motion for Vue repo](https://github.com/motiondivision/motion-vue)
- [GSAP 授權](https://gsap.com/licensing/)
- [React Spring repo](https://github.com/pmndrs/react-spring)
