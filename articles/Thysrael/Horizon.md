---
title: Horizon
summary: 用 AI 替多個來源的文章評分、去重並補上背景，產生中英文每日新聞簡報的自架工具
discovered: 2026-11-29
repo: Thysrael/Horizon
homepage: https://thysrael.github.io/Horizon/
tags: [python, ai, automation, self-hosted, beta]
rating: 推薦
source: 其他
---
# Horizon

## 📌 項目簡介

Horizon 是自架的 AI 新聞雷達：定期從 RSS、Hacker News、Reddit、GitHub 等來源抓文章，交給大型語言模型評分與篩選，再整理成中英文每日簡報。它要解決的是「好文章散落在各處，注意力有限」：Horizon 負責收集、篩選、去重，只把值得讀的內容連同背景與社群討論送到你面前。主要特色是 profile 機制，不同類型的內容各有評分標準與輸出格式，例如新聞要「為什麼重要」，技術長文要「我能用上什麼」。專案在 2026 年 2 月建立，發展很快，目前版本號仍是 0.1.0，沒有發布 GitHub release。

## ✨ 主要功能

- **核心特色**：
  - 來源：Hacker News、RSS／Atom、Reddit、Telegram 公開頻道、Twitter／X（透過 Apify）、GitHub 使用者動態與 release、OpenBB 財經新聞、OSS Insight 熱門 repo、GDELT、Google News。
  - Profile：每篇文章對應一個 profile，依該 profile 的評分標準給 0 到 10 分，低於門檻就丟掉；內建 `tech-news`、`tech-blog`、`ai-creator` 三種，改 Markdown prompt 就能自訂，多數情況不用動 Python。
  - 同一 profile 內合併重複的報導；可限制簡報總篇數與各分類的配額，避免單一熱門主題洗版。
  - 入選的文章再補上網路搜尋得到的背景，以及 Hacker News、Reddit 等來源的熱門留言。
  - 輸出 Markdown 簡報，可發布到 GitHub Pages，或透過 Email 訂閱、webhook（飛書、釘釘、Slack、Discord 等）、微信推送。
- **技術亮點**：
  - 模型支援 Anthropic、OpenAI、Azure OpenAI、Gemini、DeepSeek、MiniMax、阿里雲 DashScope、豆包與本機 Ollama；ChatGPT 訂閱戶可用帳號登入，不需要 API key。
  - 內建 MCP server，讓 AI 助手分段呼叫抓取、評分、篩選、補充與產生簡報。
  - 提供 agent skill，讓 AI 助手代為設定來源與 profile。
- **使用方式**：用 `uv` 安裝或 Docker Compose 建置，執行互動式精靈 `horizon-wizard` 回答關注主題，自動產生設定檔，再執行 `horizon` 產生過去 24 小時的簡報。要每天自動跑，啟用 repo 內附的 GitHub Actions 範本。

## 🎯 使用場景

- **適用情況**：
  - 追蹤的 RSS 與社群來源很多，想讓 AI 先篩一輪，只讀高分內容。
  - 想要每天一份附背景說明與社群觀點的科技新聞摘要，推送到信箱或團隊聊天群組。
  - 想把同一套流程接進 AI 助手，用對話調整來源與評分標準。
- **目標用戶**：關注英文科技圈（Hacker News、Reddit、技術部落格）的開發者與研究者，以及要經營資訊整理內容的創作者。
- **實際應用**：每天早上用 GitHub Actions 跑一次，抓 Hacker News 與幾十個技術部落格的 RSS，產生簡報發布到 GitHub Pages，並把摘要推送到 Slack 頻道。作者自己的 GitHub Pages 站就是持續更新的實例。

## ⚖️ 優劣分析

**優點**

- Profile 設計把「該不該讀」與「怎麼寫摘要」分開，可依內容類型調整，比單一關鍵字過濾細緻。
- 背景搜尋與社群留言讓簡報不只是標題清單。
- 模型選擇多，包含本機 Ollama，可依預算與隱私需求切換。
- MIT 授權；文件分成設定、profile、評分、來源等主題，英文、簡體中文、日文 README 都有。
- 開發活躍：最近一週仍有多次修正與文件更新，有數十名貢獻者，作者本人是主要維護者。

**限制**

- 每篇候選文章都要經過模型評分，簡報品質與費用都取決於所選模型；來源越多，API 費用越高（依架構推論，實際費用未實測）。
- 中文輸出固定是簡體：程式碼把 `zh` 輸出一律以 OpenCC 轉成簡體，要繁體中文得自行修改（依原始碼推論）。
- 版本號仍是 0.1.0，沒有 GitHub release 或 changelog，升級只能追 main 分支，設定格式可能變動。
- Twitter／X 來源需要 Apify 與 Playwright，官方 Dockerfile 沒有安裝 Playwright。
- README 有大段 AI API 服務商的贊助廣告，閱讀時要自行分辨。
- 作者的 GitHub 顯示官方網站是 horizon1123.top（來源分享站），撰寫時連線回傳 HTTP 500，無法查看。

**替代方案**

- **TrendRadar**：定位最接近，差異如下。
  - 預設來源是微博、知乎、抖音等中國平台熱榜，另有 RSS 與聯網搜尋；Horizon 偏重 Hacker News、Reddit、技術部落格這類英文科技來源。
  - TrendRadar 可以只用關鍵字篩選、完全不呼叫 AI；Horizon 的篩選建立在模型評分上，一定要接模型。
  - TrendRadar 推送管道較多（企業微信、Telegram、ntfy、Bark 等），也有排名趨勢追蹤與 MCP 對話分析；Horizon 強在每篇文章的背景補充與摘要格式。
  - TrendRadar 是 GPL-3.0、發展超過一年半、版本已到 v6；Horizon 是 MIT，較年輕。
- **一般 RSS 閱讀器**：閱讀、標記與同步的體驗較完整，但沒有 AI 評分篩選與每日簡報，要摘要得自己串接模型。

## 🛠️ 項目支援

- **安裝方式**：
  - 本機需要 Python 3.11.5 以上，建議用 `uv sync` 安裝；也可以用 `pip install -e .`。
  - Docker：`docker compose build` 後以 `docker compose run --rm horizon` 執行。
  - 財經新聞（OpenBB）與 Twitter 來源是選用的 extra，要另外安裝。
  - 排程用 GitHub Actions 範本，預設停用，改名後啟用。
- **文檔品質**：README 涵蓋安裝、設定與執行；GitHub Pages 上有設定指南、profile、評分、來源與 MCP 的獨立文件，最小設定範例清楚。
- **社群活躍度**：
  - 數十名貢獻者，作者本人是主要維護者；提交頻繁，open issue 少。
  - 有 QQ 群；曾獲 HelloGitHub 收錄。
  - 作者說明是業餘時間維護的開源專案。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 來源、評分、去重、背景補充、多管道發送都有；中文只輸出簡體 |
| 易用性 | 4 | 精靈自動產生設定，Docker 與 uv 都能跑；進階設定要讀文件 |
| 文檔品質 | 4 | 文件分主題、範例清楚，三種語言 README |
| 社群活躍度 | 4 | 提交頻繁、貢獻者數十名，核心仍集中在作者一人 |
| 長期前景 | 3 | 發展快但仍是 0.1.0、沒有正式發版流程 |

- **推薦程度**：推薦。要一份 AI 篩過、附背景說明的英文科技新聞日報，Horizon 的 profile 與評分設計比單純關鍵字過濾實用；導入前要估算模型費用，並接受版本尚未穩定。
- **適合對象**：關注英文科技圈、願意自付模型 API 費用、能自己維護設定檔的開發者。

## 🔗 參考來源

- [GitHub repo](https://github.com/Thysrael/Horizon)
- [README](https://github.com/Thysrael/Horizon#readme)
- [官方文件與每日簡報（GitHub Pages）](https://thysrael.github.io/Horizon/)
- [設定指南](https://github.com/Thysrael/Horizon/blob/main/docs/configuration.md)
- [評分機制](https://github.com/Thysrael/Horizon/blob/main/docs/scoring.md)
- [Profile 說明](https://github.com/Thysrael/Horizon/blob/main/docs/profiles.md)
- [中文輸出轉換（localization.py）](https://github.com/Thysrael/Horizon/blob/main/src/ai/localization.py)
- [MCP server 說明](https://github.com/Thysrael/Horizon/blob/main/src/mcp/README.md)
