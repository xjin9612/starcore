---
title: Claude Code Templates
summary: Claude Code 元件目錄與 CLI，用一行 npx 安裝 agents、skills、hooks、MCP 等設定
discovered: 2026-09-12
repo: davila7/claude-code-templates
homepage: https://www.aitmpl.com
tags: [nodejs, agent-skills, cli-tools, ai, resources]
rating: 可參考
source: 其他
---
# Claude Code Templates

## 📌 項目簡介

Claude Code 透過一批小設定檔擴充：skills、subagents、slash commands、hooks、MCP 與 settings，內容要自己寫。Claude Code Templates 把社群與官方的這類檔案集中成一個目錄，放在 aitmpl.com，目前近兩千個元件。網站可以搜尋、預覽元件會寫入的每個檔案，並把多個元件組成一行安裝指令。CLI 負責把檔案寫到正確位置，與既有設定合併而不是覆寫。另附本機用量儀表板、對話瀏覽器與健康檢查，這是它與純清單型專案的差異。

## ✨ 主要功能

- **核心特色**：
  - 元件類型多：Skills、Agents、Commands、MCPs、Settings、Hooks，以及較新的 Mods（改變 Claude Code 介面與行為的 plugin）、Loops（有目標、間隔與停止條件的自動流程）、專案 Templates 與 Plugins。
  - Sandboxes（E2B、Cloudflare、Docker 等隔離環境啟動器）只放參考檔，不由 CLI 安裝。
  - 本機工具：`--analytics` 監看 session 與用量，`--chats` 以手機友善介面瀏覽、搜尋對話，`--health-check` 檢查 Claude Code 安裝與專案設定。
- **技術亮點**：
  - CLI 是 Node.js 的 npm 套件。GitHub 語言統計顯示 Python 最多，來源是目錄裡打包的科學類 skills，不是 CLI 本身。
  - 兩個儀表板只聽 `127.0.0.1`，因為它們提供對話紀錄；要從其他裝置看，README 建議用 SSH port forwarding。
  - 每個 PR 由 Claude Code 的 plugin validator 檢查，並用 NVIDIA SkillSpector 掃描。
  - `--search` 用關鍵字找元件；短名稱（例如 `--agent frontend-developer`）只對應到一個元件時會自動解析。
  - README 的出處表逐項列出聚合來源與原授權，例如 anthropics/skills、obra/superpowers、wshobson/agents、K-Dense-AI/claude-scientific-skills。
- **使用方式**：
  - 執行 `npx claude-code-templates@latest` 互動瀏覽並安裝。
  - 指定元件可用 `--agent`、`--command`、`--mcp`、`--skill`、`--hook` 等參數，一行組成一整套；加 `--yes` 略過確認。
  - aitmpl.com 每個元件頁面都附上安裝指令。

## 🎯 使用場景

- **適用情況**：
  - 剛開始用 Claude Code，不知道 agent、hook 怎麼寫，想先拿能跑的範本來改。
  - 在多個專案之間快速套用同一組設定。
  - 想看自己的 session 狀態與用量，或在手機上翻對話紀錄。
- **目標用戶**：想從「直接聊天」進到「用設定檔管理工作流程」的 Claude Code 使用者。
- **實際應用**：
  - 新專案初始化時一次裝好 code review agent、測試產生指令與 GitHub MCP。
  - 把 aitmpl.com 當成 agent、hook 寫法的範例庫，看完再自己改寫。

## ⚖️ 優劣分析

**優點**

- 降低 Claude Code 進階功能的入門門檻，一行指令就能裝。
- 網站可以先預覽每個檔案再安裝，比直接複製 awesome list 裡的連結安全。
- 附帶的儀表板與健康檢查實用，不只是清單堆疊。
- 開發活躍，幾乎每天有元件更新；有獨立文件站與 CHANGELOG。
- 聚合元件的出處與授權寫得清楚。

**限制**

- 供應鏈風險：hooks 會執行 shell 指令，MCP 設定會連外部服務。安裝前要自己讀過內容，不要直接加 `--yes`。
- 品質不一：元件大量來自社群聚合，維護狀態不同，部分 agent 只是一段 prompt。
- 每次安裝會送出匿名下載計數；設 `CCT_NO_TRACKING=1` 可關閉，CI 環境預設關閉。錯誤回報預設關閉。
- 迭代快、變動多：1.31.0 一次移除十多個參數（包括 `--tunnel`、`--plugins` 等），1.33.0 曾讓目錄內 skill 的 `--skill` 安裝回報失敗，1.33.1 才修正。
- GitHub Releases 落後 npm：Releases 最新是 v1.29.7，npm 上已是 1.33.x，版本資訊要看 CHANGELOG。
- 與官方機制重疊：Claude Code 已有原生 plugin 與 marketplace。推論：長期來看，這類第三方聚合器的定位會被壓縮，它本身也在往 plugin 與 marketplace 靠攏。
- Rust 版 CLI（`cli-rust/`）已暫停開發，目前只有 Node.js 版可用。

**替代方案**

- **[anthropics/skills](https://github.com/anthropics/skills)**：Anthropic 官方 skills，數量少，但品質與相容性較有保證。
- **[wshobson/agents](https://github.com/wshobson/agents)**：agent、skill 與指令集合，以 plugin 形式安裝（未實測）。
- **[awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)**：清單型資源整理，沒有安裝工具。
- **Claude Code 原生 plugin marketplace**：官方機制，信任鏈較短。

## 🛠️ 項目支援

- **安裝方式**：`npx claude-code-templates@latest`，不需要全域安裝，需要 Node.js。Mods 需要 Claude Code 2.1.287 以上，`--plugin` 需要 2.1.288 以上。
- **文檔品質**：文件站 docs.aitmpl.com 涵蓋使用指南、CLI 參考、環境變數與目錄 API；README 簡潔，詳細變更寫在 CHANGELOG。
- **社群活躍度**：
  - 上百名貢獻者，最近一週仍有功能合併與元件更新。
  - open issue 與 PR 數量多，PR 積壓偏多。
  - 參加 Claude for Open Source、Vercel OSS、Neon Open Source 等計畫，另有商業贊助。Claude for Open Source 是 Anthropic 支援開源維護者的計畫，不代表官方認證元件品質。
- **授權條款**：MIT；聚合元件各自保留原授權，README 有逐項標註。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 元件類型齊全，附儀表板與健康檢查 |
| 易用性 | 5 | 一行 npx 指令，網站可預覽並組合安裝指令 |
| 文檔品質 | 4 | 有獨立文件站與詳細 CHANGELOG |
| 社群活躍度 | 4 | 更新頻繁；PR 積壓多 |
| 長期前景 | 3 | 迭代快但變動大，與官方 plugin 機制重疊 |

- **推薦指數**：可參考。當作範例庫與快速起步工具很方便；但元件品質不一，hooks 與 MCP 有供應鏈風險，不適合當成生產環境的長期依賴。
- **適合對象**：想快速看到 Claude Code 進階功能長什麼樣的新手，以及想在多個專案套用同一組設定的個人開發者。企業或敏感專案建議只挑需要的元件，讀過內容後手動複製；已有成熟 `.claude/` 設定的使用者效益有限。

## 🔗 參考來源

- [GitHub repo](https://github.com/davila7/claude-code-templates)
- [README](https://github.com/davila7/claude-code-templates#readme)
- [官方網站（元件目錄）](https://www.aitmpl.com)
- [文件站](https://docs.aitmpl.com)
- [CHANGELOG](https://github.com/davila7/claude-code-templates/blob/main/CHANGELOG.md)
- [環境變數（追蹤與錯誤回報設定）](https://github.com/davila7/claude-code-templates/blob/main/docs-site/cli/environment-variables.mdx)
- [cli-tool/package.json](https://github.com/davila7/claude-code-templates/blob/main/cli-tool/package.json)
- [npm 套件](https://www.npmjs.com/package/claude-code-templates)
