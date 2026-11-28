---
title: Manim（社群版）
summary: 社群維護的 Python 數學動畫框架，從 3Blue1Brown 的 manim 分支而來，文件與穩定性較佳
discovered: 2026-11-28
repo: ManimCommunity/manim
homepage: https://www.manim.community
tags: [python, framework, stable, learning]
rating: 推薦
source: 社群
---
# Manim（社群版）

## 📌 項目簡介

Manim 是用 Python 寫程式產生解說動畫的框架，3Blue1Brown 頻道的數學影片就是用它的原版製作。使用者在 `Scene` 裡建立圖形、公式與座標軸，再用 `play()` 播放變形、淡入等動畫，渲染成影片或圖片。本篇介紹的是社群版（Manim Community Edition，簡稱 ManimCE），PyPI 套件名稱是 `manim`。社群版在 2020 年從 Grant Sanderson 的 3b1b/manim 分支出來，目標是更穩定、測試更完整、文件更好、更容易上手。

## ✨ 主要功能

- **核心特色**：
  - 幾何圖形、文字、LaTeX 公式、座標系、函數圖形、向量場與 3D 場景。
  - 動畫：建立、變形（`Transform`）、淡入淡出、移動相機等，並可自訂動畫。
  - 輸出 MP4、MOV、WebM、GIF、PNG 與 PNG 序列，可調整畫質與編碼器。
  - Jupyter 的 `%%manim` magic，可在筆記本中直接渲染。
  - 外掛機制，社群有額外的物件與功能套件。
- **技術亮點**：
  - 兩種渲染器：預設的 Cairo（CPU 向量繪圖）與 OpenGL（可開即時預覽視窗）。
  - 0.19 起以 PyAV 取代外部 FFmpeg，不用另外安裝 FFmpeg。
  - 正在重構渲染流程：0.30.0 的預覽版（0.30.0a1）讓 Cairo 與 OpenGL 共用同一套執行流程，並可匯出場景時間軸的 JSON。
- **使用方式**：寫一個繼承 `Scene` 的類別，在 `construct()` 裡描述動畫，執行 `manim -p -ql example.py SceneName` 渲染並預覽。

## 🎯 使用場景

- **適用情況**：
  - 製作數學、物理、演算法的解說影片，需要精確的公式與幾何動畫。
  - 教學投影片或課程影片中的動態圖解。
  - 研究或技術簡報中，用程式碼重現同一組動畫。
- **目標用戶**：數學與理工科教師、教學影片創作者、學生、會寫 Python 的研究人員。
- **實際應用**：用 LaTeX 公式與座標軸做函數變換的動畫；在 Jupyter 筆記本中邊寫邊預覽教學用動畫。

## ⚖️ 優劣分析

**優點**

- 數學動畫的表現力強，公式、幾何與座標系的動畫是它的專長。
- MIT 授權，可自由用於商業與非商業用途。
- 文件、範例畫廊與教學完整，比原版 manimgl 好上手。
- 安裝比過去簡單：FFmpeg 已不需另外安裝，LaTeX 只有要排版公式時才需要。
- 社群活躍，有 Discord 與 Reddit，最近幾個月持續發布新版。

**限制**

- 定位是數學解說動畫，做一般行銷影片、UI 動畫或影片剪輯並不順手。
- 沒有圖形化時間軸，所有動畫都要寫程式；預覽要重新渲染，迭代速度比不上視覺化工具。
- 要排版公式就得安裝 LaTeX，完整的 TeX Live 體積很大。
- 正在進行大規模重構：README 寫明重構期間一般不接受新功能的貢獻，0.22 與 0.30 預覽版都有破壞性變更，升級前要讀 changelog。
- 社群版與 manimgl 的程式碼不相容，網路上的範例要先看 `import` 判斷是哪個版本。
- 沒有查到官方為 AI 代理提供的技能、提示或 MCP 等資源；以 Python 程式碼描述動畫，理論上適合由代理撰寫，實際效果未實測。

**替代方案**

- **manimgl（3b1b/manim）**：Grant Sanderson 自己用的原版，以 OpenGL 渲染、可互動預覽。官方 FAQ 說明它功能較實驗性，版本間的破壞性變更沒有文件記錄。最新 release 是 2024 年 12 月的 v1.7.2，之後仍有 commit。
- **Motion Canvas**：TypeScript 撰寫的解說動畫框架，有編輯器即時預覽；最新 release 是 2025 年 2 月的 alpha 版，發版已放緩（未實測）。
- **Remotion**：用 React 寫程式產生影片，適合一般影片與依資料批次產生；4 人以上的公司需付費授權。

**社群版與 manimgl 的差異**

| 面向 | Manim 社群版 | manimgl |
|---|---|---|
| Repo | ManimCommunity/manim | 3b1b/manim |
| PyPI 套件 | `manim` | `manimgl` |
| 匯入方式 | `from manim import *` | `from manimlib import *` |
| 維護者 | 社群 | Grant Sanderson |
| 渲染器 | Cairo（預設）與 OpenGL | OpenGL |
| Python | 3.11 以上 | 3.10 以上 |
| FFmpeg | 不需另外安裝 | 需要 |
| 文件與穩定性 | 文件完整，有 changelog 與遷移說明 | 功能較實驗性，破壞性變更沒有文件記錄 |

- 社群版在 2020 年中從 Grant 的 `shaders` 分支分出；2021 年初 Grant 把 `shaders` 合回主線，成為現在的 manimgl。
- 兩邊的安裝說明互不適用，兩個 README 都警告混用會出問題。
- 官方 FAQ 建議初學者用社群版；想用和 Grant 完全相同的版本才選 manimgl。

## 🛠️ 項目支援

- **安裝方式**：
  - 官方建議用 `uv`：`uv init manimations`、`cd manimations`、`uv add manim`；熟悉 Python 的人也可以直接 `pip install manim`。
  - 需要 Python 3.11 以上。
  - LaTeX 是選用：只寫純文字可以不裝；要排版公式時，Windows 建議 MiKTeX，macOS 建議 MacTeX，Linux 建議 TeX Live，也可用 TinyTeX 加上官方列出的套件。
  - FFmpeg 不必另外安裝，PyAV 的 wheel 已內含。
  - macOS 要先用 Homebrew 安裝 `cairo` 與 `pkg-config`。
  - Linux 要先安裝編譯工具、Python 開發標頭、Cairo 與 Pango 的開發套件，例如 Debian 系的 `build-essential python3-dev libcairo2-dev libpango1.0-dev`。
  - Windows 若 `uv add manim` 要求 Microsoft Visual C++，需先安裝 Microsoft C++ Build Tools。
  - 也可用 Docker 映像檔 `manimcommunity/manim`，或在 try.manim.community 線上試用。
- **文檔品質**：docs.manim.community 有安裝指南、教學、範例畫廊、完整 API 參考與每版 changelog，FAQ 清楚說明各版本差異。
- **社群活躍度**：
  - 約 400 名貢獻者；最近一個穩定版是 2026 年 10 月的 v0.22.1，11 月發布 v0.30.0a1 預覽版。
  - 有 Discord、Reddit 的 r/manim 與 X 帳號。
- **授權條款**：MIT。採雙重著作權：`LICENSE` 是 3Blue1Brown LLC，`LICENSE.community` 是 Manim Community Developers，兩者都是 MIT 授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 數學動畫所需的物件與動畫齊全；一般影片製作功能不足 |
| 易用性 | 3 | 要寫 Python、理解場景模型；排版公式要另裝 LaTeX |
| 文檔品質 | 5 | 教學、範例畫廊、API 參考與 changelog 完整 |
| 社群活躍度 | 4 | 持續發版，Discord 與 Reddit 活躍；重構期間新功能貢獻受限 |
| 長期前景 | 4 | 數學動畫的事實標準之一；重構完成前 API 仍會變動 |

- **推薦指數**：推薦。要用程式碼做數學或理工解說動畫時，社群版 Manim 是文件最完整、最容易上手的選擇。重構期間會有破壞性變更，正式專案要固定版本；一般行銷或 UI 影片較適合 Remotion。
- **適合對象**：會寫 Python 的教師、學生與教學影片創作者，以及想重現 3Blue1Brown 風格動畫的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/ManimCommunity/manim)
- [README](https://github.com/ManimCommunity/manim#readme)
- [官方網站](https://www.manim.community)
- [官方文件](https://docs.manim.community/en/stable/)
- [本機安裝指南](https://docs.manim.community/en/stable/installation/uv.html)
- [安裝 FAQ（各版本差異）](https://docs.manim.community/en/stable/faq/installation.html)
- [0.19.0 changelog（以 PyAV 取代 FFmpeg）](https://docs.manim.community/en/stable/changelog/0.19.0-changelog.html)
- [v0.22.1 release notes](https://github.com/ManimCommunity/manim/releases/tag/v0.22.1)
- [v0.30.0a1 release notes（預覽版）](https://github.com/ManimCommunity/manim/releases/tag/v0.30.0a1)
- [LICENSE](https://github.com/ManimCommunity/manim/blob/main/LICENSE)
- [LICENSE.community](https://github.com/ManimCommunity/manim/blob/main/LICENSE.community)
- [3b1b/manim（manimgl）](https://github.com/3b1b/manim)
- [Motion Canvas](https://github.com/motion-canvas/motion-canvas)
