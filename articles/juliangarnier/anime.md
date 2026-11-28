---
title: Anime.js
summary: 框架無關的 JavaScript 動畫引擎，v4 改為模組化 ES modules API，支援 CSS 與 SVG
discovered: 2026-11-28
repo: juliangarnier/anime
homepage: https://animejs.com
tags: [javascript, frontend, stable, production]
rating: 推薦
source: 社群
---
# Anime.js

## 📌 項目簡介

Anime.js 是 Julian Garnier 開發的 JavaScript 動畫引擎，可以替 CSS 屬性、SVG、DOM 屬性與一般 JavaScript 物件做動畫。它不綁定任何前端框架，以命令式的函式呼叫建立動畫與時間軸。2025 年 4 月發布的 v4 是完整重寫，改為模組化、以 ES modules 為主的 API，並加入計時器、拖曳、捲動觸發、SVG 變形等功能。專案以 MIT 授權免費提供，靠 GitHub Sponsors 維持。

## ✨ 主要功能

- **核心特色**：
  - `animate()`：補間、關鍵影格、彈簧與多種 easing，支援 CSS 變數。
  - `createTimeline()`：時間軸，支援標籤與相對位置（如 `"<"`、`"+=100"`）。
  - `createTimer()`：與動畫同步的計時器，可取代 `setTimeout()`、`setInterval()`。
  - `createAnimatable()`：適合跟著游標這類頻繁變化數值的動畫。
  - `createDraggable()`：帶物理效果與邊界限制的拖曳。
  - `onScroll()`：依捲動位置觸發或同步動畫。
  - SVG 工具：`morphTo()` 形狀變形、`createMotionPath()` 沿路徑移動、`createDrawable()` 描線動畫。
  - 文字：`splitText()` 拆分文字，4.4 起有 `scrambleText()` 亂碼揭示效果。
  - `createLayout()`（4.3 起）：在兩個版面狀態之間補間。
  - `waapi.animate()`：改用瀏覽器原生的 Web Animations API 執行動畫。
- **技術亮點**：
  - v4 的主要改變（依 v4.0.0 與後續 release notes）：
    - 全域的 `anime()` 改為具名匯出，例如 `import { animate, stagger } from 'animejs'`。
    - 新增 `composition` 參數，控制同一屬性上多個動畫是取代、疊加還是各自獨立。
    - `createScope()` 讓一組動畫共用預設值、回應 media query，並可一次 `revert()`，方便在元件中清理。
    - 4.2 起每個模組都能用子路徑單獨引入，例如 `animejs/animation`、`animejs/timeline`。
    - 4.5 新增 adapter API 與內建的 three.js adapter，可動畫非 DOM 目標。
  - 套件附 TypeScript 型別宣告，同時提供 ESM、CJS 與 UMD 版本。
  - bundle 大小（官方數字）：官網首頁列出完整版 24.50 KB，並逐一列出各模組大小，例如 Timer 5.60 KB、Draggable 6.41 KB；首頁沒有註明是否為 gzip 後的大小。WAAPI 文件頁寫 `waapi.animate()` 約 3KB，JS 版 `animate()` 約 10KB。
- **使用方式**：`npm install animejs` 後以 ES modules 引入需要的函式；React 專案依官方文件在 `useEffect` 裡建立 `createScope()`，卸載時呼叫 `revert()`。

## 🎯 使用場景

- **適用情況**：
  - 原生 JavaScript 或任何框架的網站，需要時間軸編排的複雜動畫。
  - SVG 描線、形狀變形、沿路徑移動這類插畫型動畫。
  - 行銷頁、作品集、互動展示，需要拖曳、捲動觸發或文字特效。
  - 用 three.js 的專案，想用同一套 API 動畫 3D 物件與材質。
- **目標用戶**：前端工程師、互動設計師、做創意網站的開發者。
- **實際應用**：Landing page 的進場動畫、Logo 的 SVG 描線動畫、跟著捲動播放的說明段落。

## ⚖️ 優劣分析

**優點**

- 框架無關，在原生 JavaScript、React、Vue 等環境都能使用。
- 模組化：只引入需要的部分，小型動畫可改用 3KB 的 WAAPI 版本。
- 功能涵蓋時間軸、拖曳、捲動、SVG、文字與版面動畫，不需要額外外掛。
- MIT 授權，商業使用沒有限制，也沒有付費版。

**限制**

- v4 與 v3 的 API 不相容，舊專案升級要照官方遷移指南改寫。
- 次版本也有破壞性變更：4.2 移除 `interpolate()` 並把部分 easing 移出核心；4.4 固定 transform 的套用順序，並改了函式型數值的參數。升級前要讀 release notes。
- 沒有 React 或 Vue 的宣告式元件；在 React 中要自己管理 scope 與清理，寫法比 Motion 繁瑣。
- 維護主要靠作者一人（依提交紀錄推論）。正式版最近一次是 4.5.0（2026-06-22），GitHub 上有上百個未關閉的 issue。
- repo 有 `5.0.0-beta.3` 分支，最近一次提交在 2026-11-02；v5 的內容與發布時間沒有官方說明，不確定。

**替代方案**

定位差異是依各家官方文件的功能範圍推論。

- **GSAP**：功能與外掛最多的動畫函式庫，ScrollTrigger 等生態成熟。2025 年 4 月 30 日起改用免費的 Webflow 自訂授權，可商用，但禁止用來打造與 Webflow 競爭的視覺動畫工具。需要最完整的外掛與教學資源時選 GSAP；想要 MIT 授權與較小的模組化 bundle 時選 Anime.js。
- **Motion**：以 React 宣告式元件為主，擅長版面動畫、離場動畫與手勢，也有原生 JavaScript 與 Vue 版。核心為 MIT 授權，進階元件與範例在付費的 Motion+。React 專案的介面動畫選 Motion 較自然；SVG 插畫或時間軸編排為主時，Anime.js 較直接。

## 🛠️ 項目支援

- **安裝方式**：
  - npm：`npm install animejs`。
  - CDN：套件設定 jsDelivr 與 unpkg 預設載入 UMD 壓縮版（`dist/bundles/anime.umd.min.js`）。
- **文檔品質**：animejs.com 的文件涵蓋每個模組的參數、方法與回呼，有 React 整合說明與 easing 編輯器。框架整合只有原生 JavaScript 與 React 兩份指南。v3 到 v4 的遷移指南放在 GitHub wiki。
- **社群活躍度**：
  - 數十名貢獻者，2025 年起每隔數週到數月發布一個 v4 版本。
  - 主要開發集中在作者本人，資金來自 GitHub Sponsors。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 時間軸、拖曳、捲動、SVG、文字、版面都內建；沒有框架元件 |
| 易用性 | 4 | API 一致、上手快；次版本的破壞性變更要留意 |
| 文檔品質 | 4 | 官方文件逐模組說明；框架整合指南只有 React |
| 社群活躍度 | 3 | 發版穩定，但主要靠作者一人，未關閉的 issue 多 |
| 長期前景 | 4 | 長期維護的老牌專案，v5 已在開發分支 |

- **推薦指數**：推薦。需要框架無關、MIT 授權、可按模組引入的動畫引擎時，Anime.js 是很好的選擇，特別適合 SVG 與時間軸動畫。React 介面動畫優先考慮 Motion，需要大量現成外掛時考慮 GSAP。
- **適合對象**：原生 JavaScript 或多框架環境的前端工程師，以及製作創意網站與互動展示的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/juliangarnier/anime)
- [README](https://github.com/juliangarnier/anime#readme)
- [官方網站](https://animejs.com)
- [官方文件](https://animejs.com/documentation)
- [Using with React](https://animejs.com/documentation/getting-started/using-with-react)
- [Web Animation API（waapi.animate）](https://animejs.com/documentation/web-animation-api)
- [v4.0.0 release notes](https://github.com/juliangarnier/anime/releases/tag/v4.0.0)
- [v4.2.0 release notes](https://github.com/juliangarnier/anime/releases/tag/v4.2.0)
- [v4.4.0 release notes](https://github.com/juliangarnier/anime/releases/tag/v4.4.0)
- [v4.5.0 release notes](https://github.com/juliangarnier/anime/releases/tag/v4.5.0)
- [v3 到 v4 遷移指南](https://github.com/juliangarnier/anime/wiki/Migrating-from-v3-to-v4)
- [GSAP 授權](https://gsap.com/licensing/)
- [Motion](https://motion.dev)
