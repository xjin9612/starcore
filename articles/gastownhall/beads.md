---
title: Beads
summary: 給 AI 程式設計代理用的 issue tracker，以依賴圖記住任務，讓代理跨對話接續長期工作
discovered: 2026-07-15
repo: gastownhall/beads
homepage: https://beads.gascity.com
tags: [golang, cli-tools, ai, stable]
rating: 可參考
source: 其他
---
# Beads

## 📌 項目簡介

Beads（指令 `bd`）是專為 AI 程式設計代理設計的 issue tracker，由 Steve Yegge 在 2025 年 10 月發布，repo 現在由 Gas Town Hall 組織維護。它要解決代理「失憶」的問題：context window 用完或開新對話時，代理會忘記專案目標與進度。Beads 用有依賴關係的任務圖取代散亂的 markdown 計畫，代理每次開工先查「哪些任務可以做」，做完再關閉，長期工作因此能跨 session 接續。資料存在 Dolt（可版本控制的 SQL 資料庫），可透過 git remote 在多台機器與多個代理之間同步。

## ✨ 主要功能

- **核心特色**：
  - `bd ready` 列出沒有未完成阻擋項的任務；`bd update <id> --claim` 以原子操作認領任務。
  - 雜湊式 ID（如 `bd-a1b2`），多代理、多分支同時建立任務也不會撞號；階層式 ID 表示 epic、任務與子任務。
  - 依賴類型包含 blocks、related、parent-child，另有 `relates-to`、`duplicates`、`supersedes` 等知識圖連結。
  - 壓縮（compaction）：把已關閉的舊任務做語意摘要，節省 context window。
  - `bd remember` 與 `bd prime`：存下專案知識，開工時注入代理的上下文。
  - 跨專案依賴：用 `external:<project>:<capability>` 引用其他專案的任務。
  - 附加功能：GitHub Issues 同步、訊息型任務、`bd rules` 整理 `.claude/rules`。
- **技術亮點**：
  - 單一 Go 執行檔。預設內嵌 Dolt，單一寫入者；`--server` 模式接外部 `dolt sql-server`，支援多個同時寫入者。
  - 跨機器同步走 `bd dolt push`／`pull`，資料存在 git remote 的 `refs/dolt/data`；`.beads/issues.jsonl` 只是匯出檔，不是資料來源。
  - 實驗性的 HTTP 後端（`bd serve`、`bd connect`），可讓多個用戶端共用一台伺服器。
- **使用方式**：全域安裝 `bd` 一次，在專案中執行 `bd init`。它會寫入 `AGENTS.md`，並安裝 Claude Code、Codex、Cursor 的整合；其他代理用 `bd setup <agent>` 設定。之後代理照指示用 `bd` 管理任務。

## 🎯 使用場景

- **適用情況**：
  - 用 Claude Code、Codex 等代理做跨多個 session 的長期開發，需要代理記得做到哪。
  - 多個代理在不同分支或機器上同時工作，需要共用任務清單又不想衝突。
  - 想要結構化的任務管理，但不想為了代理導入 Jira 這類系統。
- **目標用戶**：重度使用程式設計代理的開發者、實驗多代理協作的人。
- **實際應用**：讓代理把一個大功能拆成 epic 與子任務，每次對話開始先跑 `bd ready` 認領下一項，完成後關閉，阻擋項解除的任務自動浮現。

## ⚖️ 優劣分析

**優點**

- 安裝簡單：Homebrew、npm 或安裝腳本，不需另外架伺服器。
- 專為代理設計：JSON 輸出、可認領的就緒任務、開工時注入上下文，與一般 issue tracker 的出發點不同。
- 支援的代理多：內建 Claude Code、Codex、Cursor、Copilot、Factory Droid 等設定，也有 MCP 伺服器 `beads-mcp`。
- 社群生態豐富：官方文件列出多個社群做的 TUI、網頁介面、VS Code 擴充與桌面應用。
- 版本已進入 1.x，FAQ 表示核心功能穩定並遵循 semantic versioning。

**限制**

- 架構變動大：早期以 SQLite 加 git 追蹤的 JSONL 為主，現在改以 Dolt 為資料來源；舊的教學與社群文章多已不適用。
- 升級不只換執行檔：跨 schema 遷移時，要指定一個 clone 執行 `bd migrate schema` 並推送，其他 clone 再 `bd bootstrap`；舊版執行檔打不開新版資料庫。
- 預設開啟匿名使用統計（只含指令名稱、版本與作業系統），要用 `bd metrics off` 或 `DO_NOT_TRACK=1` 關閉。
- 文件細節多、篇幅長，曾有使用者在 issue 批評 AI 生成風格難以閱讀。
- 代理是否確實使用 Beads 取決於代理本身遵守指示的程度，曾有使用者回報 Claude Code 搭配 Opus 4.5 時不用 bd（相關 issue 已關閉，現況未實測）。
- `go install` 預設不含內嵌 Dolt，只能用 server 模式；要完整功能需開 cgo 或改用其他安裝方式。

**替代方案**

- **GitHub Issues 加 gh CLI**：不必多裝工具，但沒有就緒任務與依賴圖這類為代理設計的功能。
- **Markdown TODO 或計畫檔**：最簡單，但任務一多就難以維護，多代理同時編輯容易衝突。
- **Linear 等 SaaS**：適合人類團隊；給代理用需透過 API 或 MCP 串接（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - Homebrew（macOS、Linux，官方建議）：`brew install beads`。
  - npm：`npm install -g @beads/bd`。
  - 安裝腳本：`curl -fsSL https://raw.githubusercontent.com/gastownhall/beads/main/scripts/install.sh | bash`，會驗證 release 的 checksum。
  - `go install`、Arch AUR、從原始碼建置；Windows 原生支援，不需 MSYS 或 MinGW。
  - Claude Code 另有 plugin，VS Code 的 Copilot 用 MCP 伺服器（`uv tool install beads-mcp`）。
- **文檔品質**：beads.gascity.com 涵蓋安裝、同步概念、各代理設定、疑難排解與 FAQ，邊界情況寫得很細。缺點是篇幅長、密度高，新手不容易找到重點。
- **社群活躍度**：
  - 數百名貢獻者，發版頻繁；目前正式版是 1.3.x，1.4.0 在 release candidate 階段。
  - repo 由 `steveyegge/beads` 移到 `gastownhall/beads`，舊網址會轉址。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 依賴圖、認領、壓縮、記憶、跨專案與多機同步都有 |
| 易用性 | 3 | 安裝與 `bd init` 簡單；Dolt 同步與升級流程複雜 |
| 文檔品質 | 3 | 內容詳盡但冗長，不易快速上手 |
| 社群活躍度 | 5 | 貢獻者多、發版頻繁，周邊工具豐富 |
| 長期前景 | 4 | 已進入 1.x 並有組織維護；架構仍在快速演進 |

- **推薦指數**：可參考。概念新穎，開創了「給代理用的 issue tracker」這個類別，適合長期、多 session 或多代理的開發。代價是 Dolt 帶來的同步與升級複雜度，以及代理不一定確實遵守的問題；單人、短期的專案用 markdown 計畫檔就夠了。
- **適合對象**：重度使用 Claude Code、Codex 等代理，願意花時間調整工作流程的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/gastownhall/beads)
- [README](https://github.com/gastownhall/beads#readme)
- [官方文件](https://beads.gascity.com)
- [安裝說明](https://github.com/gastownhall/beads/blob/main/docs/getting-started/installation.md)
- [FAQ](https://github.com/gastownhall/beads/blob/main/docs/reference/faq.md)
- [社群工具清單](https://github.com/gastownhall/beads/blob/main/docs/community-tools.md)
- [v1.3.4 release](https://github.com/gastownhall/beads/releases/tag/v1.3.4)
- [Issue #376：文件風格的批評](https://github.com/gastownhall/beads/issues/376)
- [Issue #429：與 Opus 4.5 加 Claude Code 的相容性](https://github.com/gastownhall/beads/issues/429)
