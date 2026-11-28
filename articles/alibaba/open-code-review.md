---
title: Open Code Review
summary: 阿里巴巴開源的 AI 程式碼審查 CLI，以確定性工程管線搭配 LLM Agent，產出精確到行的審查意見
discovered: 2026-09-24
repo: alibaba/open-code-review
homepage: https://open-codereview.ai
tags: [golang, code-quality, ai, devops, stable]
rating: 推薦
source: 其他
---
# Open Code Review

## 📌 項目簡介

Open Code Review（指令是 `ocr`）是 AI 程式碼審查 CLI，源自阿里集團內部的 AI Code Review 助手。官方表示它在內部用了兩年，服務數萬名開發者，2026 年 5 月開源並發布 v1.0.0。它針對用通用 Agent（例如 Claude Code 加 Skills）做審查的三個問題：變更一大就只看部分檔案、回報的行號對不上、prompt 稍微改動品質就大幅波動。它的做法是把「不能出錯」的步驟交給程式邏輯，把「需要判斷」的步驟交給 Agent。

## ✨ 主要功能

- **核心特色**：
  - Diff 審查：工作區變更、分支區間（merge-base）、單一 commit 三種模式。
  - 全檔掃描：`ocr scan` 不依賴 diff，適合稽核陌生的程式碼庫。
  - 內建多語言規則集，涵蓋 NPE、執行緒安全、XSS、SQL injection 等。
  - 中斷的審查可用 session id 接續。
  - 委派模式：OCR 只負責選檔、規則解析與覆蓋要求，實際審查交給你正在用的 Coding Agent，不需要另外設定 API key。
  - Session Viewer：在瀏覽器回放審查結果，可標記已修正或忽略。
- **技術亮點**：
  - 確定性工程負責檔案篩選，以及把相關檔案（例如 `message_en.properties` 與 `message_zh.properties`）綁成一個審查單元。
  - 每個審查單元是上下文隔離的 sub-agent，可以並行，大型變更集也穩定。
  - 規則依檔案特徵以模板引擎比對，只注入相關規則。
  - 評論定位與評論反思是獨立模組，分別改善位置與內容的準確度。
  - Agent 的工具集依內部大量 tool-call 紀錄分析而來。
- **使用方式**：用 npm 安裝 `@alibaba-group/open-code-review` 後，以 `ocr config provider`、`ocr config model` 設定模型，再在專案目錄執行 `ocr review`。要接 Coding Agent 時，執行 `npx skills add alibaba/open-code-review` 安裝 skill，或安裝各平台的 plugin。

## 🎯 使用場景

- **適用情況**：
  - PR／MR 進入人工審查前的第一道自動過濾。
  - CI 自動審查：官方文件涵蓋 GitHub Actions、GitLab CI、GitFlic CI 與 Gerrit。
  - 接手陌生專案時做整體稽核（`ocr scan`）。
  - 已在用 Claude Code、Codex、Cursor、Kimi Code、OpenCode，想要更穩定的審查流程。
- **目標用戶**：需要規模化程式碼審查的團隊、在意 LLM API 成本的團隊，以及希望 AI 審查「少而準」的工程師。
- **實際應用**：
  - 在 CI 執行 `ocr review --format json --output result.json`，把結構化結果回寫到 PR。
  - 在 Claude Code 安裝 plugin，用 slash command 觸發委派模式，沿用現有的模型設定。
  - 透過 MCP 擴充審查 Agent 可用的外部工具。

## ⚖️ 優劣分析

**優點**

- 精準度優先：官方 benchmark 顯示，同樣的底層模型下，Precision 與 F1 明顯高於 Claude Code，token 用量約為 1/9，速度也較快。
- 方法論有大規模驗證：在阿里內部生產環境用了兩年。
- 整合面廣：CLI、CI/CD、多種 Coding Agent plugin、MCP、OpenTelemetry。
- 模型不綁定：相容 OpenAI 與 Anthropic API，也能加自訂 provider。
- 治理文件齊全：有 GOVERNANCE、ROADMAP、ASSURANCE_CASE，取得 OpenSSF Best Practices Gold 徽章。

**限制**

- Recall 較低：官方說明這是刻意的取捨，寧可漏報也不誤報，不適合當唯一的安全防線。
- Benchmark 由官方自建：AACR-Bench（50 個開源 repo、200 個 PR、10 種語言、1,505 個人工標註問題）已公開在 Hugging Face，但比較對象與條件由官方選定，仍要用自家程式碼實測（未實測）。
- 需要 Git 2.41 以上，舊版 CI runner 可能要升級。
- 除了委派模式都要自備 LLM 端點，程式碼會送到所選的模型供應商；有合規要求時要評估。
- 開源才半年就發了一百多個版本，迭代很快；設定格式與指令在 1.x 期間是否維持相容，沒有找到明確承諾（推論）。
- open issue 與 PR 累積到數百件，回應速度跟不上關注度（推論）。

**替代方案**

- **CodeRabbit**：SaaS 型 AI PR 審查，開箱即用，但不是開源自控（未實測）。
- **PR-Agent（Qodo）**：開源的 AI PR 助手，偏重 PR 工作流整合（未實測）。
- **Claude Code 加審查 skill**：通用 Agent 方案，Recall 高，但噪音與成本也高。
- **Semgrep、SonarQube**：傳統靜態分析，結果確定，但沒有語意推理（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - npm：`npm install -g @alibaba-group/open-code-review`。
  - 另有安裝腳本（`install.sh`、`install.ps1`）、GitHub Release 預編譯執行檔與從原始碼建置（Go）。
  - 支援 Windows、macOS、Linux。
- **文檔品質**：官網文件涵蓋 Quickstart、CLI Reference、審查規則、設定、MCP、CI/CD、Telemetry 與 FAQ；README 有英、簡中、日、韓、俄、土耳其、法、越八種語言版本。
- **社群活躍度**：
  - 由阿里巴巴維護，上百名貢獻者，發版非常頻繁，幾乎每週都有新版。
  - 有 Contributing、Code of Conduct、Governance 文件與 GitHub Discussions。
  - ROADMAP 列出 JetBrains plugin、ACP adapter 等計畫；目前已有 VSCode 擴充套件。
- **授權條款**：Apache-2.0。OpenTelemetry 遙測預設關閉。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | diff 審查、全檔掃描、委派模式、CI 與多種 Agent 整合都有 |
| 易用性 | 4 | npm 一行安裝加互動式設定；原生模式要自備 LLM |
| 文檔品質 | 5 | 官網文件完整，README 有八種語言 |
| 社群活躍度 | 4 | 大廠維護、發版頻繁；issue 與 PR 積壓多 |
| 長期前景 | 4 | 治理文件與路線圖完整；開源版本才半年，相容性承諾不明 |

- **推薦指數**：推薦。開源 AI 程式碼審查工具裡架構思路最清楚的之一，值得直接在團隊 CI 試跑。它刻意犧牲 Recall，benchmark 也是官方自建，還不到同類首選、直接導入的程度。
- **適合對象**：已有 CI 流程、想導入 AI 審查但受不了噪音與成本的團隊；重度使用 Coding Agent、想讓審查結果更穩定的個人開發者。要求高 Recall 的安全稽核要搭配 SAST 工具；程式碼完全不能外送又沒有自架 LLM 的環境不適合。

## 🔗 參考來源

- [GitHub repo](https://github.com/alibaba/open-code-review)
- [README](https://github.com/alibaba/open-code-review#readme)
- [官方網站](https://open-codereview.ai)
- [ROADMAP](https://github.com/alibaba/open-code-review/blob/main/ROADMAP.md)
- [GOVERNANCE](https://github.com/alibaba/open-code-review/blob/main/GOVERNANCE.md)
- [Telemetry 文件原始檔](https://github.com/alibaba/open-code-review/blob/main/pages/src/content/docs/en/telemetry.md)
- [AACR-Bench 資料集](https://huggingface.co/datasets/Alibaba-Aone/aacr-bench)
- [OpenSSF Best Practices 徽章](https://www.bestpractices.dev/projects/13328)
- [v1.0.0 release](https://github.com/alibaba/open-code-review/releases/tag/v1.0.0)
- [v1.14.4 release](https://github.com/alibaba/open-code-review/releases/tag/v1.14.4)
