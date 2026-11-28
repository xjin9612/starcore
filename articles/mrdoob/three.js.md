---
title: three.js
summary: 瀏覽器 3D 的基礎函式庫，提供 WebGL 與 WebGPU 渲染器、場景圖、材質與載入器，範例與教學豐富
discovered: 2026-11-28
repo: mrdoob/three.js
homepage: https://threejs.org
tags: [javascript, frontend, framework, stable, production]
rating: 必備
source: 社群
---
# three.js

## 📌 項目簡介

three.js 是在瀏覽器裡繪製 3D 的 JavaScript 函式庫，目標是易用、輕量、跨瀏覽器的通用 3D 函式庫。它把 WebGL 與 WebGPU 的底層 API 包成場景、相機、幾何、材質、燈光等物件，開發者不必自己寫著色器與緩衝區管理就能做出 3D 畫面。產品展示、資料視覺化、互動網站、WebXR 與網頁遊戲都常以它為基礎，react-three-fiber 這類上層工具也建在它之上。目前的建置包含 `WebGLRenderer` 與 `WebGPURenderer`，SVG 與 CSS3D 渲染器以 addon 形式提供。

## ✨ 主要功能

- **核心特色**：
  - 場景圖、多種相機、幾何體、PBR 材質、燈光與陰影。
  - 動畫系統、骨架動畫、`InstancedMesh` 與 `BatchedMesh` 等大量物件的繪製方式。
  - addons 提供載入器（glTF、OBJ 等）、相機控制器、後製效果與工具函式。
  - WebXR 支援，可以做 VR 與 AR 內容。
  - 線上編輯器 threejs.org/editor，可以匯入模型、調整場景。
- **技術亮點**：
  - `WebGPURenderer`：官方 manual 稱它是下一代渲染器。瀏覽器支援 WebGPU 時用 WebGPU 後端，不支援時自動退回 WebGL 2 後端。要從 `three/webgpu` 匯入，初始化是非同步的。
  - TSL（three.js shading language）：用 JavaScript 寫著色器，依後端轉成 WGSL 或 GLSL；搭配新的節點材質系統與後製流程，也能寫 compute shader。
  - `WebGLRenderer` 仍持續維護，manual 建議純 WebGL 2 的應用繼續用它，但不打算再加入大型新功能。
  - 版本號是 `r` 加流水號，目前是 r187；npm 套件對應 `0.187.0`。沒有語意化版本，每版都可能有破壞性變更，升級要看 wiki 的 Migration Guide。
- **使用方式**：`npm install three` 後以 `import * as THREE from 'three'` 匯入，或在 HTML 用 import map 從 CDN 載入。建立場景、相機與渲染器，把物件加進場景，在 `setAnimationLoop()` 裡呼叫 `render()`。

## 🎯 使用場景

- **適用情況**：
  - 網頁要加入 3D 模型展示、產品設定器或互動動畫。
  - 用 3D 呈現地圖、點雲或大量資料。
  - 製作 WebXR 體驗或輕量的網頁遊戲。
  - 學習電腦圖學與即時渲染，需要可以直接修改的範例。
- **目標用戶**：前端工程師、創意開發者、資料視覺化工程師、3D 與遊戲開發的初學者。
- **實際應用**：用 `GLTFLoader` 載入 Blender 匯出的 glTF 模型，以 `OrbitControls` 讓使用者旋轉檢視，嵌在電商的產品頁。

## ⚖️ 優劣分析

**優點**

- 生態系最廣的網頁 3D 函式庫：教學、範例、第三方套件與問答資源都多。
- API 抽象程度適中：比直接寫 WebGL 簡單，又保留對渲染細節的控制。
- 官方範例數百個，涵蓋 WebGL、WebGPU、WebXR 與各種載入器，可以直接看原始碼。
- 已提供 WebGPU 路線，同一份程式在不支援 WebGPU 的瀏覽器會退回 WebGL 2。
- MIT 授權，商業使用沒有限制。

**限制**

- 定位是渲染函式庫，不是完整的遊戲引擎：物理、UI、資源管線、編輯器工作流程要自己組合或找第三方套件。
- 沒有語意化版本：每版會移除舊的 deprecated API（例如 r187 移除 r177 標記為 deprecated 的程式碼），長期專案要固定版本並定期遷移。
- `WebGPURenderer` 在 manual 中仍標示為實驗性狀態：`ShaderMaterial`、`RawShaderMaterial`、`onBeforeCompile()` 與 `EffectComposer` 都不支援，要改寫成節點材質與 TSL。部分場景可能缺功能，或效能不如 `WebGLRenderer`。
- 發版間隔不固定：2026 年從 r183 到 r187，間隔一到三個月。舊版說明常與新版 API 不一致，網路上的舊教學要對照版本。
- 大型場景的效能調校、記憶體釋放（`dispose()`）要自己處理，manual 有專章說明。

**替代方案**

- **Babylon.js**：TypeScript 寫成的完整 3D 引擎，內建物理整合、GUI、Inspector 與 WebGPU 支援，授權 Apache-2.0。需要「引擎」而不只是渲染器時可以考慮（未實測）。
- **react-three-fiber**：pmndrs 維護的 React 渲染器，用 JSX 宣告 three.js 場景，搭配 drei 等輔助套件。它建在 three.js 之上，不是取代品；React 專案常用它（未實測）。
- **PlayCanvas**：開源的網頁遊戲引擎（engine 是 MIT 授權），另有線上協作編輯器。適合需要視覺化編輯流程的團隊（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - npm：`npm install three`；WebGPU 版本從 `three/webgpu` 匯入，TSL 從 `three/tsl` 匯入。
  - CDN：以 import map 載入 `three.module.js` 或 `three.webgpu.js`。
  - addons 路徑是 `three/addons/`，對應 repo 的 `examples/jsm`。
  - 完整 clone repo 約 2 GB，README 建議用 `--depth=1`。
- **文檔品質**：
  - API 文件涵蓋所有類別，包含 `WebGPURenderer` 與 TSL。
  - manual 從安裝、基本概念到陰影、後製、WebXR、效能最佳化都有專文，另有 `WebGPURenderer` 的導入與遷移說明。
  - 官方範例頁是最實用的學習資源；wiki 有 Migration Guide。
  - 問答管道有官方 Discourse 論壇、Discord 與 Stack Overflow。
- **社群活躍度**：
  - 兩千多名貢獻者（含匿名），預設分支是 `dev`，最近兩週持續有提交，沒有封存。
  - 最新版是 2026-10-30 的 r187，前一版 r186 在 2026-09-24。
  - 每個 release 都附 milestone 與遷移說明的連結。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 渲染、材質、動畫、載入器、WebXR、WebGPU 都有；遊戲引擎層要自己補 |
| 易用性 | 4 | 入門範例短；進階效能與著色器仍需圖學基礎 |
| 文檔品質 | 4 | API、manual、範例完整；舊教學與新版 API 常不一致 |
| 社群活躍度 | 5 | 貢獻者多，論壇與第三方生態廣 |
| 長期前景 | 5 | 網頁 3D 的事實標準，已經轉向 WebGPU 與 TSL |

- **推薦指數**：必備。在網頁上做 3D，three.js 是生態最廣、資源最多的起點，上層工具也多半以它為基礎。新專案可以評估 `WebGPURenderer` 與 TSL，但它仍標示為實驗性；要穩定時先用 `WebGLRenderer`，並固定版本。
- **適合對象**：要在網頁加入 3D 內容的前端與創意開發者，以及想學即時渲染的初學者。需要完整遊戲引擎工具鏈的團隊，可以先比較 Babylon.js 或 PlayCanvas。

## 🔗 參考來源

- [GitHub repo](https://github.com/mrdoob/three.js)
- [README](https://github.com/mrdoob/three.js#readme)
- [官方網站](https://threejs.org)
- [官方範例](https://threejs.org/examples/)
- [API 文件](https://threejs.org/docs/)
- [Manual](https://threejs.org/manual/)
- [Manual：WebGPURenderer](https://threejs.org/manual/#en/webgpurenderer)
- [Migration Guide](https://github.com/mrdoob/three.js/wiki/Migration-Guide)
- [r187 release notes](https://github.com/mrdoob/three.js/releases/tag/r187)
- [Releases](https://github.com/mrdoob/three.js/releases)
- [Babylon.js](https://github.com/BabylonJS/Babylon.js)
- [react-three-fiber](https://github.com/pmndrs/react-three-fiber)
- [PlayCanvas engine](https://github.com/playcanvas/engine)
