---
title: LobeHub
summary: 開源的 AI 代理工作區，支援多家模型、MCP 與技能市集，能加進團隊聊天室，可自架
discovered: 2026-08-22
repo: lobehub/lobehub
homepage: https://lobehub.com
tags: [typescript, ai, fullstack, self-hosted, stable]
rating: 推薦
source: 其他
---
# LobeHub

## 📌 項目簡介

LobeHub 是開源的 AI 代理工作區，前身是 AI 聊天介面 Lobe Chat，repo 也從 `lobehub/lobe-chat` 改名而來。現在的定位是「團隊裡的超級代理」：代理可以加進 Discord、Slack、Telegram 等團隊聊天室，接手任務、平行處理、累積記憶，交出成果後由人驗收。底層仍是多模型的聊天與代理平台，可接 OpenAI、Claude、Gemini、DeepSeek 與 Ollama 等 40 多個供應商。可以用官方雲端版，也可以自架。

## ✨ 主要功能

- **核心特色**：
  - 代理：自訂系統角色、模型、技能、連接器、網頁搜尋與記憶；內建代理 Lobe AI 開箱即用。
  - 代理團隊：多個代理以循序、平行、反覆或辯論方式協作。
  - 任務：把工作交給代理、追蹤狀態、在留言中追問，可單次或排程執行。
  - 頻道：在 Discord、Slack、Telegram、LINE、WeChat、Feishu 等平台建立自己的機器人。
  - 外部代理：接入 Claude Code、Codex 等程式設計代理；GitHub 整合以合併 PR 代表驗收，檢查失敗就退回給代理。
  - 資源庫與 Pages：上傳文件讓代理引用，或與代理一起寫長文件。
  - 市集：代理、MCP 伺服器與 `SKILL.md` 格式的技能，可一鍵加入工作區。
- **技術亮點**：TypeScript 全端應用（Next.js 加 Vite SPA）。自架版以 PostgreSQL 存資料，搭配 Redis、S3 相容儲存與 SearXNG 搜尋。用到的連接器與技能按代理逐一啟用，執行時才載入，避免提示過長。
- **使用方式**：網頁版（app.lobehub.com）、macOS／Windows／Linux 桌面版、iOS／Android 行動版，或自架。桌面版可在本機執行 MCP 連接器與本機工具。

## 🎯 使用場景

- **適用情況**：
  - 想在一個介面切換多家模型，並保有自己的對話與資料。
  - 團隊想讓 AI 代理在既有聊天室裡接任務、回報進度。
  - 想自架內部 AI 助手，並以 SSO 管理登入。
- **目標用戶**：想要私有 AI 工作區的開發者、小型團隊、企業的內部工具負責人。
- **實際應用**：自架後接上公司的模型供應商與 Ollama 本機模型，讓代理在 Slack 回答內部文件問題、整理每日摘要。

## ⚖️ 優劣分析

**優點**

- 介面設計完成度高，設計團隊出身，視覺與互動細緻。
- 模型供應商選擇多，也能接本機模型。
- 市集整合代理、MCP 伺服器與技能，不必自己找與設定。
- 部署選擇多：雲端版、桌面版、Docker Compose、Vercel 等一鍵部署平台。
- 開發非常活躍，正式版一週數版。

**限制**

- 授權不是純 Apache-2.0：LobeHub Community License 限制「修改後散布衍生作品」需取得商業授權。不改原始碼直接商用則允許。
- 自架門檻比早期高：Docker Compose 會啟動 PostgreSQL、Redis、檔案儲存、搜尋與代理閘道；Vercel 部署需先準備資料庫、S3 相容儲存與多個金鑰。
- 產品從聊天介面轉向代理平台，功能多、概念多，只想要單純聊天介面的人會覺得複雜。
- 更新頻繁，介面與設定常變動，自架版升級需要跟進文件。
- 雲端版的代理任務依方案計費，價格請以官網為準。

**替代方案**

- **Open WebUI**：自架聊天介面，與 Ollama 整合緊密，適合以本機模型為主的情境（未實測）。
- **LibreChat**：多供應商的自架聊天介面，定位較接近傳統 ChatGPT 介面（未實測）。
- **NextChat（ChatGPT Next Web）**：輕量的跨平台聊天介面，部署簡單但功能較少（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 雲端版：開啟 app.lobehub.com，有免費方案與付費訂閱。
  - 桌面與行動版：從官網下載頁取得。
  - 自架（建議）：執行官方的 `setup.sh` 產生設定，再 `docker compose up -d`，開啟 `http://localhost:3210`；支援 Linux、macOS，Windows 需透過 WSL 2。
  - 一鍵部署：Vercel、Zeabur、Sealos、RepoCloud、Alibaba Cloud。
- **文檔品質**：lobehub.com/docs 分成使用、自架、環境變數、認證與開發，各供應商有設定指南。內容完整，但產品變動快，部分頁面與實際介面可能有落差（推論）。
- **社群活躍度**：
  - 數百名貢獻者；預設分支是 `canary`，每天有 nightly 與 canary 預覽版。
  - 有 Discord 社群，問題回報走 GitHub Issues。
- **授權條款**：LobeHub Community License，以 Apache-2.0 為基礎，加上衍生作品的商業授權條款，並約定貢獻者同意作者調整授權。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 多模型、代理團隊、任務、頻道、記憶、市集一應俱全 |
| 易用性 | 4 | 雲端與桌面版上手快；自架要準備多個元件 |
| 文檔品質 | 4 | 文件分類清楚，涵蓋自架與環境變數；變動快 |
| 社群活躍度 | 5 | 正式版一週數版，貢獻者眾多 |
| 長期前景 | 4 | 團隊投入大且有雲端營收；產品定位仍在調整，授權有附加條件 |

- **推薦指數**：推薦。開源 AI 工作區中功能最完整、介面最精緻的選擇之一，雲端版與自架版都能用。要修改後散布時需先確認授權；只要簡單的自架聊天介面時，Open WebUI 等方案更輕量。
- **適合對象**：想要多模型 AI 工作區、願意跟上頻繁更新的開發者與小型團隊。

## 🔗 參考來源

- [GitHub repo](https://github.com/lobehub/lobehub)
- [README](https://github.com/lobehub/lobehub#readme)
- [官方網站](https://lobehub.com)
- [使用文件：取得 LobeHub](https://lobehub.com/docs/usage/getting-started/get-lobehub)
- [自架文件](https://lobehub.com/docs/self-hosting/start)
- [方案與價格](https://lobehub.com/pricing)
- [LICENSE](https://github.com/lobehub/lobehub/blob/canary/LICENSE)
- [v2.3.6 release notes](https://github.com/lobehub/lobehub/releases/tag/v2.3.6)
