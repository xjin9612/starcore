---
title: Remotion
summary: 用 React 寫程式產生影片的框架，可本機、伺服器或 AWS Lambda 渲染；一定規模以上的公司需付費授權
discovered: 2026-11-28
repo: remotion-dev/remotion
homepage: https://www.remotion.dev
tags: [react, typescript, framework, stable, automation]
rating: 推薦
source: 社群
---
# Remotion

## 📌 項目簡介

Remotion 讓開發者用 React 元件描述影片的每一格畫面，再渲染成 MP4 等影片檔。畫面用 HTML、CSS、SVG、Canvas 與 WebGL 繪製，動畫由目前的格數（frame）計算，所以影片可以版本控制、參數化，也能依資料大量產生。專案由 Remotion 公司開發，原始碼公開，但不是開源授權：個人與小公司免費，一定規模以上的公司要購買 Company License。官方近期把 AI 程式設計代理當作主要使用方式之一，提供 Agent Skills 與各代理的外掛。

## ✨ 主要功能

- **核心特色**：
  - 以 React 元件組合影片：`<Composition>` 定義尺寸、fps 與長度，`useCurrentFrame()` 取得目前格數，`interpolate()`、`spring()` 計算動畫值。
  - Remotion Studio：在瀏覽器預覽、調整 props、從介面觸發渲染。
  - 參數化渲染：同一個元件傳入不同資料，批次產生個人化影片。
  - Player：把 Remotion 影片嵌進一般 React 應用程式，做互動式預覽或線上編輯器。
  - 官方套件涵蓋字幕、字型、轉場、Lottie、Three.js、Tailwind 等。
- **技術亮點**：
  - 伺服器端渲染時用 Chrome Headless Shell 逐格截圖，再交給內建的 FFmpeg 編碼。
  - 渲染途徑多：Node.js／Bun API、AWS Lambda 平行分段渲染、GCP Cloud Run、Vercel Sandbox，以及在瀏覽器內用 WebCodecs 的 client-side rendering。
  - 給 AI 代理的官方資源：
    - Agent Skills：`/remotion-create`、`/remotion-render`、`/remotion-docs` 等技能，原始碼在 repo 的 `packages/skills`。
    - Claude Code、Codex、Cursor、GitHub Copilot、Kimi Code 的外掛。
    - Remotion Studio 提供 WebMCP 工具，讓代理檢視與操作 Studio；官方文件寫明主流代理中目前只有 ChatGPT Codex 支援，工具的輸入輸出格式尚不穩定。
    - 文件網址加上 `.md` 即可取得 Markdown 版，方便代理讀取。
- **使用方式**：用 `npx create-video@latest` 建立專案，`npm run dev` 開啟 Studio，在 Studio 或用 `npx remotion render` 輸出影片。也可以先用 `npx remotion skills add` 安裝 Agent Skills，再交給程式設計代理產生影片。

## 🎯 使用場景

- **適用情況**：
  - 要依資料大量產生影片，例如年度回顧、個人化行銷影片、資料視覺化影片。
  - 團隊熟悉 React，想用程式碼與元件庫管理動態設計，而不是用 After Effects 手動製作。
  - 要做線上影片編輯器或 prompt-to-video 這類產品。
  - 讓 AI 程式設計代理寫程式產生影片。
- **目標用戶**：前端開發者、做影片自動化的產品團隊、會寫程式的內容創作者。
- **實際應用**：用 Render Server 範本架設渲染服務，接收資料後產生影片；或在 AWS Lambda 上平行渲染大量短片。

## ⚖️ 優劣分析

**優點**

- 用熟悉的 React 與網頁技術做影片，CSS 與現有元件庫都能直接用。
- 影片是程式碼，可以版本控制、code review、參數化與自動化。
- 渲染選項完整，從本機到 Lambda 都有官方方案；FFmpeg 已內建，不用另外安裝。
- 文件量大，官方提供 Agent Skills 與外掛，對 AI 代理的支援是同類工具中最完整的（依官方文件的比較推論，未實測各家代理的實際效果）。
- 發版非常頻繁，最近一個月內有多個 4.0.x 版本。

**限制**

- 授權不是開源：4 人以上的營利組織要付費，評估導入前要先確認自己是否需要 Company License。
- 渲染靠逐格截圖瀏覽器畫面，長影片或高解析度的渲染時間與成本比較高（依架構推論，未實測）。
- 系統需求較嚴：macOS 需 15 以上；Linux 需 glibc 2.35 以上並安裝額外套件，不支援 Alpine 與 NixOS。
- Cloud Run 方案是 Alpha，官方表示沒有積極開發；Lambda 受 15 分鐘逾時與磁碟大小限制，太長的影片要改用自架伺服器。
- 寫動畫要理解「以格數計算畫面」的模型；CSS animation、`transition`、`@keyframes` 與 `setTimeout` 驅動的動畫會造成閃爍或錯誤畫面。
- 5.0 尚未發布，官方已列出破壞性變更：最低 Node 版本提高到 22、Company License 用戶必須開啟遙測回報渲染次數。

**替代方案**

- **Motion Canvas**：TypeScript 撰寫、以 generator 函式描述動畫，適合解說影片；MIT 授權。最新 release 是 2025 年 2 月的 v3.18.0-alpha.0，發版已放緩（未實測）。
- **Manim（社群版）**：Python 的數學動畫框架，公式與幾何動畫較方便，但不適合一般行銷影片；MIT 授權。
- **After Effects**：設計師常用的商業動態設計軟體，手動製作效率高，但不適合大量依資料產生影片（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 需要 Node.js 16 以上（4.x 版）或 Bun 1.0.3 以上。
  - 新專案：`npx create-video@latest`，可選範本與是否安裝 Agent Skills；也支援 pnpm、yarn、bun。
  - 既有專案可另外安裝 `remotion` 與 `@remotion/cli` 等套件。
  - 瀏覽器：第一次渲染時自動把 Chrome Headless Shell 下載到 `node_modules`，也可用 `npx remotion browser ensure` 預先下載；官方不建議用系統套件管理器裝 Chrome。
  - FFmpeg：4.0 起內建在 `@remotion/renderer`，不用另外安裝。
  - Lambda 與 Cloud Run 的執行環境已包含瀏覽器。
- **文檔品質**：官方文件超過 1,200 頁，涵蓋 API、渲染方案比較、授權 FAQ 與代理使用教學，另有範本與 Discord。內容齊全。
- **社群活躍度**：
  - 約 400 名貢獻者，幾乎每週都有新的 4.0.x 版本。
  - Discord 是主要的支援管道，也有付費的優先支援與專家名單。
- **授權條款**：Remotion License，原始碼公開但不是開源授權。
  - **免費**：個人；3 人以下的營利組織；非營利組織；尚未商業使用的評估階段。免費授權也可商業使用。
  - **Company License**：其他營利組織都需要。官方價格頁列出兩種方案，可並用：
    - Remotion for Automators：每次渲染 0.01 美元，每月最低 100 美元，適合批次渲染與影片產品。
    - Remotion for Creators：每人每月 25 美元，適合手動製作影片。
  - **Enterprise**：每月 500 美元起，含專屬支援管道與客製條款。
  - **禁止**：複製或修改 Remotion 的程式碼，拿去販售、出租或再授權自己的衍生版本。
  - **人數計算**：依公司總人數；合作的外包或接案人員一起操作同一個專案時，人數要合併計算。只交付成品影片時，客戶不算在內。AI 代理不需要座位，使用代理的人才需要。
  - 內建的 FFmpeg 執行檔以 GPLv2+ 授權散布。
  - 價格以官方頁面為準，本文依撰寫當天的內容整理。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 製作、預覽、嵌入、多種渲染途徑與代理整合都有官方方案 |
| 易用性 | 4 | 熟悉 React 就容易上手；以格數計算動畫與部署渲染服務要花時間學 |
| 文檔品質 | 5 | 文件量大且有渲染方案比較與授權 FAQ |
| 社群活躍度 | 5 | 公司全職開發，幾乎每週發版 |
| 長期前景 | 4 | 付費授權提供營收來源；授權條款是導入的主要顧慮 |

- **推薦指數**：推薦。要用程式碼產生影片、尤其是依資料批次產生時，Remotion 是功能最完整的選擇，也是目前對 AI 代理支援最多的影片框架。4 人以上的公司要把授權費用算進成本，追求開源授權的專案應改看 Motion Canvas 或 Manim。
- **適合對象**：熟悉 React 的開發者、要做影片自動化或線上影片編輯產品的團隊，以及想讓 AI 代理產生影片的個人與小團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/remotion-dev/remotion)
- [README](https://github.com/remotion-dev/remotion#readme)
- [LICENSE.md](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)
- [官方網站](https://www.remotion.dev)
- [授權與條款](https://www.remotion.dev/docs/license)
- [Company License 價格](https://www.remotion.dev/docs/license/pricing)
- [授權 FAQ](https://www.remotion.dev/docs/license/faq)
- [Agent Skills](https://www.remotion.dev/docs/agents/skills)
- [代理外掛](https://www.remotion.dev/docs/agents/plugins)
- [WebMCP](https://www.remotion.dev/docs/agents/webmcp)
- [安裝與系統需求](https://www.remotion.dev/docs)
- [Chrome Headless Shell](https://www.remotion.dev/docs/miscellaneous/chrome-headless-shell)
- [FFmpeg 授權](https://www.remotion.dev/docs/miscellaneous/ffmpeg-license)
- [4.0 遷移說明（FFmpeg 內建）](https://www.remotion.dev/docs/4-0-migration)
- [5.0 遷移說明（尚未發布）](https://www.remotion.dev/docs/5-0-migration)
- [不要使用 CSS 動畫](https://www.remotion.dev/docs/troubleshooting/css-animations)
- [伺服器端渲染方案比較](https://www.remotion.dev/docs/compare-ssr)
- [Remotion Lambda](https://www.remotion.dev/docs/lambda)
- [Cloud Run](https://www.remotion.dev/docs/cloudrun)
- [Client-side rendering](https://www.remotion.dev/docs/client-side-rendering/)
- [v4.0.547 release notes](https://github.com/remotion-dev/remotion/releases/tag/v4.0.547)
- [Motion Canvas](https://github.com/motion-canvas/motion-canvas)
