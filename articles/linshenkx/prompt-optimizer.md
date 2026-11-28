---
title: Prompt Optimizer
summary: 提示詞優化、測試與比較工具，有網頁、桌面、Chrome 擴充與 Docker 版，資料預設存在本機
discovered: 2026-11-29
repo: linshenkx/prompt-optimizer
homepage: https://prompt.always200.com
tags: [typescript, vue, ai, self-hosted, stable]
rating: 推薦
source: 其他
---
# Prompt Optimizer

## 📌 項目簡介

Prompt Optimizer（提示詞優化器）幫你改寫 AI 提示詞，並在同一個介面測試、比較與保存改寫結果。它以自己設定的模型改寫 system prompt 或 user prompt，再把新舊版本丟給同一個或多個模型比較輸出，判斷提示詞是否真的變好。它提供線上版、桌面版、Chrome 擴充與 Docker 自架四種用法；應用資料預設存在本機，模型請求直接送到你設定的供應商，不經過作者的伺服器。近期版本把範圍擴大到圖片與影片提示詞。

## ✨ 主要功能

- **核心特色**：
  - 優化模式：system prompt、user prompt、變數模板與多訊息上下文，可多輪迭代。
  - Arena：同一個任務交給多個模型或參數設定，並排比較輸出。
  - 分析與評估：單一結果評估、多結果比較評估，以及依評估結果自動改寫。
  - 進階測試：上下文變數、多輪對話測試、Function Calling（OpenAI 與 Gemini）。
  - 收藏：提示詞存成可重用的資產，有版本歷史、範例與完整備份匯出。
  - 圖片與影片：文生圖、圖生圖、多圖生成；v2.17.0 新增影片工作區，網頁與桌面版可直接呼叫 Seedance、MiniMax Hailuo 生成短片比較。
  - MCP Server：Docker 版在 `/mcp` 路徑提供 `optimize-user-prompt`、`optimize-system-prompt`、`iterate-prompt` 三個工具。
- **技術亮點**：
  - TypeScript monorepo，分成 core、ui、web、desktop、extension、mcp-server 套件。
  - 介面用 Vue 3 加 Naive UI，桌面版用 Electron；v2.17.0 起桌面版資料改存 SQLite。
  - 模型支援 OpenAI、Gemini、DeepSeek、Grok、智譜、SiliconFlow、MiniMax 等，另可設定多組 OpenAI 相容的自訂端點（例如 Ollama）。
- **使用方式**：打開線上版，在 Model Manager 新增一個文字模型並測試連線，接著在 User Prompt 工作區輸入提示詞，按優化後比較並複製結果。

## 🎯 使用場景

- **適用情況**：
  - 寫好的提示詞效果不穩，想有系統地改寫並驗證差異。
  - 要替同一個任務挑模型，想並排比較多個模型的輸出。
  - 團隊想在內網自架一個共用的提示詞工具，金鑰不交給第三方服務。
- **目標用戶**：常寫提示詞的開發者、內容與產品人員，以及要調整 system prompt 的 AI 應用開發者。
- **實際應用**：把客服機器人的 system prompt 交給它改寫，用多輪對話測試新舊版本，再把較好的版本存進收藏。

## ⚖️ 優劣分析

**優點**

- 上手門檻低：線上版免安裝，填入 API key 就能用。
- 不只改寫，還能測試、比較與評估，判斷改寫是否有效。
- 資料預設存在瀏覽器或本機，請求直接送到模型供應商。
- 發版頻繁：2026 年 11 月就有多個正式版與 beta，release notes 中英並列，並標出升級注意事項。
- 部署選擇多：Vercel、Cloudflare、Docker、Docker Compose 都有官方說明。

**限制**

- 網頁版（含線上版、Vercel、Docker）都是純前端，會碰到瀏覽器 CORS 限制，部分商業 API 無法直接連；要改用桌面版或自架 API 代理。
- HTTPS 的線上版連不到 HTTP 的本機 Ollama（混合內容限制），要用桌面版或以 HTTP 存取的 Docker 版。
- 公開部署時不能預先設定 `VITE_*` API key，這些值會出現在瀏覽器下載的前端檔案裡；README 也明確提醒。
- macOS 桌面版沒有簽章，第一次開啟要手動移除 quarantine 屬性；Chrome 商店版本可能因審核落後最新版。
- 開發高度集中在作者一人，絕大多數 commit 來自作者本人，長期維護依賴個人投入（推論）。
- 改寫品質取決於你接的模型與內建模板，工具本身無法保證改寫一定比原版好。

**替代方案**

- **OpenAI Playground、Anthropic Console 的提示詞改寫功能**：直接用模型廠商的工具，免部署，但綁定該廠商的模型（未實測）。
- **promptfoo**：以設定檔與 CLI 做提示詞測試與評估，適合放進 CI，沒有改寫為主的圖形介面（未實測）。
- **PromptPerfect**：商業 SaaS 的提示詞優化服務（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 線上版：prompt.always200.com。
  - 桌面版：從 GitHub Releases 下載 Windows `.exe`、macOS `.dmg`、Linux `.AppImage`；Windows 與 Linux 支援 App 內更新。
  - Chrome 擴充：Chrome Web Store。
  - Docker：`linshen/prompt-optimizer` 映像，以 `ACCESS_PASSWORD` 開啟密碼保護；repo 另附 Docker Compose 檔。
  - Vercel、Cloudflare 一鍵部署；本機開發需要 Node.js 24 與 pnpm 10.6.1。
- **文檔品質**：README 中英雙語，FAQ 寫清楚 CORS 與混合內容的解法；另有 docs.always200.com 使用文件、部署指南與 MCP 說明，部分 MCP 文件只有中文。
- **社群活躍度**：
  - 三十多名貢獻者，作者是主要開發者。
  - open issue 只有個位數，作者會積極處理或關閉 issue（推論）；有 GitHub Discussions 與交流群。
  - 2025 年 2 月建立，至今仍密集發版。
- **授權條款**：
  - LICENSE 開頭寫明「licensed under the GNU Affero General Public License v3.0 only」，後面附 AGPL-3.0 全文。
  - GitHub 把授權顯示為 NOASSERTION，原因是 LICENSE 開頭多了這段說明，GitHub 的自動辨識沒有比對成功（推論）。
  - 2025 年 10 月由 MIT 改為 AGPL-3.0，更早的版本仍是 MIT。
  - README 說明可以商用與修改；但散布軟體或以網路服務提供他人使用時，必須公開原始碼。
  - repo 與 README 都沒有另外提供商業授權或閉源授權的管道。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 改寫、比較、評估、收藏、圖片與影片工作區、MCP 都有 |
| 易用性 | 4 | 線上版免安裝；CORS 與本機模型連線要選對版本 |
| 文檔品質 | 4 | README 與 FAQ 清楚，另有使用文件；部分文件只有中文 |
| 社群活躍度 | 4 | 發版頻繁、issue 處理快；開發集中在作者一人 |
| 長期前景 | 4 | 持續擴充功能；單人維護是主要風險 |

- **推薦指數**：推薦。開源提示詞優化工具裡功能最完整的之一，線上版就能試，桌面版解決 CORS 問題，資料留在本機。要把它包進閉源的對外服務時，需先評估 AGPL-3.0 的影響。
- **適合對象**：常寫提示詞、想有系統地改寫並比較模型輸出的開發者與內容工作者；想在內網自架共用提示詞工具的團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/linshenkx/prompt-optimizer)
- [README](https://github.com/linshenkx/prompt-optimizer#readme)
- [官方網站](https://always200.com)
- [線上版](https://prompt.always200.com)
- [使用文件：Quick Start](https://docs.always200.com/en/user/quick-start/)
- [LICENSE](https://github.com/linshenkx/prompt-optimizer/blob/develop/LICENSE)
- [授權由 MIT 改為 AGPL-3.0 的 commit](https://github.com/linshenkx/prompt-optimizer/commit/68540b2)
- [v2.17.0 release notes](https://github.com/linshenkx/prompt-optimizer/releases/tag/v2.17.0)
- [MCP Server 使用說明](https://github.com/linshenkx/prompt-optimizer/blob/develop/docs/user/mcp-server_en.md)
