---
title: Vercel Agent Skills
summary: Vercel 官方的 agent skill 合集，涵蓋 React 效能、UI 審查、部署與成本優化
discovered: 2026-12-12
repo: vercel-labs/agent-skills
homepage: https://skills.sh/vercel-labs/agent-skills
tags: [react, agent-skills, frontend, ai, devops]
rating: 推薦
source: 社群
---
# Vercel Agent Skills

## 📌 項目簡介

Vercel Agent Skills 是 Vercel 維護的 AI coding agent skill 合集，採用 Agent Skills 格式。它把 Vercel 工程團隊的 React、Next.js 經驗與 Vercel 平台操作寫成 agent 可讀的指示。agent 遇到相關任務時自動載入對應的 skill，不必每次在 prompt 裡交代規則。2026-12-12 查看時，`skills/` 下有 9 套 skill。多數是純 Markdown 的指示與規則檔；`vercel-optimize` 例外，附有可執行的 Node 腳本。repo 放在 `vercel-labs` 組織下，這是 Vercel 放實驗性專案的組織。

## ✨ 主要功能

- **核心特色**：
  - `react-best-practices`：React 與 Next.js 效能規則，依影響程度分 8 類，從消除 waterfall、縮小 bundle 到 JavaScript 微優化。SKILL.md 寫 70 條規則，`rules/` 目錄也是 70 個規則檔。
  - `composition-patterns`：React 元件組合模式，處理 boolean prop 氾濫，涵蓋 compound component 與 state lifting，共 8 條規則。
  - `react-native-skills`：React Native 與 Expo 最佳實踐，涵蓋 FlashList、Reanimated、expo-image 等，`rules/` 下有 36 個規則檔。
  - `react-view-transitions`：React View Transition API 的用法，包含 `<ViewTransition>`、`addTransitionType` 與 Next.js `next/link` 的 `transitionTypes`。
  - `web-design-guidelines`：依 Web Interface Guidelines 審查 UI 程式碼，涵蓋無障礙、focus、表單、動畫、排版、i18n，輸出 `file:line` 格式的結果。
  - `writing-guidelines`：依 Vercel 寫作手冊審查文件，涵蓋語氣、結構、程式碼範例與排版。
  - `deploy-to-vercel`：部署到 Vercel，優先走已連結專案的 git push，其次用 Vercel CLI，沒登入時用 `--temporary` 臨時部署。
  - `vercel-cli-with-tokens`：用 access token 操作 Vercel CLI，不走互動式 `vercel login`。
  - `vercel-optimize`：稽核已部署專案的成本、效能、快取與函式用量，產出依影響排序的建議。
- **技術亮點**：
  - 規則一條一檔，以 `async-`、`bundle-`、`server-` 等前綴分類，並標示 CRITICAL 到 LOW 的影響等級，agent 能先處理影響大的問題。
  - `vercel-optimize` 採「指標優先」：先用 `vercel metrics`、`vercel usage` 收集近 14 天的正式環境數據，再由固定的 gate 腳本決定要查哪些路由，只讀被點名的檔案。建議只能引用內建文件清單，版本不符的引用會被刪除。
  - `web-design-guidelines` 把上游規則固定在特定 commit，並記錄 SHA-256，執行時不從網路抓規則。
  - 每次 `main` 上的 skill 有變動，CI 會發一個 GitHub Release，附 discovery index 與每套 skill 的打包檔。
- **使用方式**：安裝後不必下指令，對 agent 說「Review this React component for performance issues」「Deploy my app」即可觸發對應 skill。

## 🎯 使用場景

- **適用情況**：
  - 用 agent 寫 React 或 Next.js，想讓產出的程式碼避開常見效能問題。
  - 上線前請 agent 做一次 UI 無障礙與 UX 檢查。
  - 專案在 Vercel 上，想讓 agent 處理部署，或找出帳單與慢路由的原因。
  - 團隊想參考成熟的 skill 寫法，例如規則分檔、影響分級與固定上游版本。
- **目標用戶**：React、Next.js、React Native 開發者，以及部署在 Vercel 的團隊。
- **實際應用**：請 agent 用 `vercel-optimize` 稽核 Next.js App Router 專案，從 Function Invocations 與快取命中率找出最貴的路由，再依建議改成 ISR 或加快取。

## ⚖️ 優劣分析

**優點**

- 內容來自 Vercel 工程團隊，React 與 Next.js 規則的來源可信度高。
- 規則以影響分級，適合讓 agent 審查時排出修正優先順序。
- 部署類 skill 有安全設計：`deploy-to-vercel` 預設部署 preview，git push 前要先問使用者；`vercel-cli-with-tokens` 要求用環境變數傳 token，不放在 `--token` 參數裡。
- `vercel-optimize` 先看實際指標再看程式碼，不做全 repo 掃描，建議有數據依據。
- 維護活躍：最新提交在 2026-12-11，近兩個月持續有修正。

**限制**

- 授權不明確：repo 沒有 LICENSE 檔，GitHub 的 license API 回 404。只有 README 最後一行寫 MIT，部分 SKILL.md 的 frontmatter 也標 `license: MIT`。要商用或改作的團隊，建議先確認。
- 9 套裡有 3 套綁定 Vercel 平台；不用 Vercel 的人，能用的是 React 相關的 4 套與兩套審查 skill。
- README 數字落後：React 規則寫 40+，實際 70 條；React Native 寫 16 條，實際 36 個規則檔；README 也沒列出 `vercel-cli-with-tokens`。
- `vercel-cli-with-tokens` 指示 agent 用 `printenv` 與 `grep` 從環境變數、`.env` 找 token。這些指令會把 token 值印進 agent 的 context。
- `deploy-to-vercel` 的無登入路線用未固定版本的 `npx vercel@latest`。`--temporary` 臨時部署會把程式碼上傳到 Vercel；skill 也提醒不要分享 claim URL。
- `vercel-optimize` 需要 Vercel CLI v53 以上、Node.js 20 以上；路由層級的建議需要付費的 Observability Plus。框架支援以 Next.js 最完整，Astro 有限，Hono、Remix 預設不支援。
- 位在 `vercel-labs` 組織，代表 Vercel 沒把它當正式產品承諾長期支援（推論）。

**替代方案**

- **自行撰寫 skill 或 `CLAUDE.md`、`AGENTS.md` 規則**：完全掌控內容，但要自己累積規則。
- **skills.sh 上其他作者的 skill**：同一個 registry 有大量社群 skill，品質不一，需逐一查看。
- **Vercel 官方文件加一般 linter**：`eslint-plugin-react-hooks`、`eslint-plugin-jsx-a11y` 能抓部分規則，但不涵蓋架構層級的建議（未實測比較）。

## 🛠️ 項目支援

- **安裝方式**：
  - 通用：`npx skills add vercel-labs/agent-skills`，透過 skills.sh 的 CLI 安裝。
  - 也能下載 Release 裡單套 skill 的打包檔，或直接複製 `skills/` 下的資料夾到 agent 的 skills 目錄。
  - `skills/` 下另有 5 個 `.zip`，供需要上傳壓縮檔的環境使用。
- **文檔品質**：README 說明每套 skill 的用途與觸發時機。各 skill 的 SKILL.md 寫得具體，`vercel-optimize` 另有 README、CONTRIBUTING 與完整的 references。README 的部分數字與 skill 清單沒跟上現況。
- **社群活躍度**：
  - 2026-12-12 的數字：35,838 stars、3,142 forks、29 位貢獻者、217 個 open issue 與 PR。
  - Release 由 CI 自動產生，tag 是 commit hash，不是語意化版本；最新一個在 2026-12-11。各 skill 的版本號寫在 SKILL.md 的 frontmatter。
  - CI 跑 `react-best-practices` 的驗證與建置，以及 discovery index 打包。`packages/vercel-optimize-tests` 有測試，但兩個 workflow 都沒跑它。
- **授權條款**：README 寫 MIT，但 repo 沒有 LICENSE 檔，法律上不夠明確。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 涵蓋 React 效能、UI 審查、部署與成本稽核；多數只服務 React 與 Vercel |
| 易用性 | 4 | 一行安裝、自然語言觸發；`vercel-optimize` 的前置條件多 |
| 文檔品質 | 4 | SKILL.md 具體；README 數字與清單落後 |
| 社群活躍度 | 5 | 三萬多 stars、29 位貢獻者、每月都有提交 |
| 長期前景 | 4 | Vercel 有推廣 skills.sh 的動機；仍屬 labs 專案，授權待補 |

- **推薦程度**：推薦。React 與 Next.js 開發者用 agent 寫程式時，這是來源最可信的規則集之一，安裝成本也低。不列為必備的原因有三：三分之一的 skill 綁定 Vercel；授權沒有 LICENSE 檔；token 與臨時部署的處理需要使用者自己留意。
- **適合對象**：用 AI coding agent 開發 React、Next.js、React Native 的開發者，以及部署在 Vercel、想讓 agent 處理部署與成本分析的團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/vercel-labs/agent-skills)
- [README](https://github.com/vercel-labs/agent-skills#readme)
- [skills.sh 頁面](https://skills.sh/vercel-labs/agent-skills)
- [Agent Skills 格式](https://agentskills.io/)
- [react-best-practices SKILL.md](https://github.com/vercel-labs/agent-skills/blob/main/skills/react-best-practices/SKILL.md)
- [vercel-optimize SKILL.md](https://github.com/vercel-labs/agent-skills/blob/main/skills/vercel-optimize/SKILL.md)
- [deploy-to-vercel SKILL.md](https://github.com/vercel-labs/agent-skills/blob/main/skills/deploy-to-vercel/SKILL.md)
- [vercel-cli-with-tokens SKILL.md](https://github.com/vercel-labs/agent-skills/blob/main/skills/vercel-cli-with-tokens/SKILL.md)
- [web-design-guidelines SKILL.md](https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/SKILL.md)
- [Releases](https://github.com/vercel-labs/agent-skills/releases)
