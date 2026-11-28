---
title: Lightpanda Browser
summary: 用 Zig 從零打造、專為 AI agent 與自動化設計的無頭瀏覽器，相容 CDP，不是 Chromium 的分支
discovered: 2026-09-06
repo: lightpanda-io/browser
homepage: https://lightpanda.io
tags: [multi-lang, cli-tools, ai, automation, stable]
rating: 推薦
source: 其他
---
# Lightpanda Browser

## 📌 項目簡介

Lightpanda 是從零重寫的無頭瀏覽器，目標是取代「在伺服器上跑 Headless Chrome」這個昂貴又難維運的做法。它不是 Chromium 或 WebKit 的分支，瀏覽器核心用 Zig 撰寫，只嵌入必要的元件：v8 執行 JavaScript、libcurl 處理 HTTP、html5ever 解析 HTML，並且不做圖形渲染。要解決的問題很明確：現代網頁大量依賴 JavaScript，單純的 HTTP 抓取拿不到內容；但為了執行 JS 拉進整套 Chrome，在爬蟲、AI agent 這類高併發場景下，記憶體與 CPU 成本會失控。2026 年 10 月發布 1.0，官方宣告可用於正式環境，之後大約每週發一個修正版。

## ✨ 主要功能

- **核心特色**：
  - CDP server：實作 Chrome DevTools Protocol，Puppeteer、Playwright 把 `browserWSEndpoint` 指向 `ws://127.0.0.1:9222` 即可沿用既有腳本；也支援 WebDriver BiDi。
  - CLI 直接抓取：`lightpanda fetch --dump markdown` 一行輸出頁面內容，另有 `html`、`structured_data`（JSON-LD、OpenGraph 等），以及純文字排版的 `png`／`pdf`；可用 `--wait-selector` 等選項控制等待條件。
  - Agent 模式：`lightpanda agent` 用自然語言或 slash command 操作瀏覽器，完成導覽、點擊、填表與擷取結構化資料。模型支援 Anthropic、OpenAI、Gemini、Vertex AI、Mistral、OpenRouter、任何 OpenAI 相容端點，以及 Ollama、llama.cpp 等本機模型；`--no-llm` 進入純 REPL。
  - PandaScript：agent session 用 `/save` 匯出成 JavaScript 腳本，再用 `lightpanda run` 重播。開發時用 LLM，上線後不需要模型，執行結果固定、不花 token。
  - 內建 MCP server：支援 stdio 與 HTTP。HTTP 模式下每條連線各有獨立的瀏覽 session（頁面、cookie、記憶體），多個 agent 也可以共用同一個 session。
  - 爬蟲選項：`--obey-robots` 遵守 robots.txt、自訂 HTTP header、proxy、網路攔截、cookie 管理、內建廣告阻擋。
- **技術亮點**：
  - 沒有渲染引擎，這是效能來源，也是最大的功能邊界。
  - Agent 與瀏覽器在同一個 process，工具呼叫直接操作 DOM，不經過 CDP 往返。
  - 每天以 Web Platform Tests 驗證 API 相容性並公開結果。
  - 官方 benchmark：在 AWS EC2 m5.large 上以 chromedp 抓 933 個真實網頁，抓 100 頁時記憶體峰值 123MB 對 Headless Chrome 的 2GB（約 16 倍），執行時間 5 秒對 46 秒（約 9 倍）。這是廠商自己的測試，實際差距隨網站複雜度變化，未實測。
- **使用方式**：用 Homebrew、AUR、Docker 或直接下載執行檔安裝，`lightpanda serve` 啟動 CDP server 給既有的 Puppeteer／Playwright 腳本連線，或用 `lightpanda fetch` 抓單頁、`lightpanda mcp` 接 AI 客戶端。

## 🎯 使用場景

- **適用情況**：
  - 要執行 JS 才拿得到內容、又要大量併發的抓取工作。
  - AI agent 的網頁存取層，或 RAG 資料管線的網頁擷取。
  - CI 中不需要視覺驗證的輕量 E2E 檢查。
- **目標用戶**：做爬蟲與資料工程的團隊、自建 AI agent 基礎設施的開發者、被 Headless Chrome 資源成本困擾的維運人員。
- **實際應用**：把現有 Puppeteer 爬蟲的連線端點換成 Lightpanda，同樣的機器規格跑更多併發；或掛成 Claude 等 MCP 客戶端的瀏覽器工具，讓 agent 能實際操作網頁。

## ⚖️ 優劣分析

**優點**

- 資源佔用與啟動速度的差距，直接反映在雲端費用與併發數上（依官方 benchmark）。
- 相容 CDP，遷移成本低，可以先在非關鍵工作上試行。
- Agent、MCP、腳本錄製與重播都是內建功能，不用再疊一層框架。
- PandaScript「開發期用 LLM、執行期不用」的設計，解決 agent 方案在正式環境成本高、行為不可控的問題。
- 發版節奏穩定：1.0 之後大約每週一個修正版，正式版之前先發 release candidate。

**限制**

- 沒有圖形渲染：無法產生真正的截圖、做視覺回歸測試，也處理不了依賴實際排版（元素座標、可見性）的操作。
- Web API 仍在補齊：1.0 剛發布兩個月，複雜網站可能遇到不支援的 API，導入前要用自己的目標網站測試（推論，依 WPT 結果與 release notes 持續補 API）。
- 1.0 起預設強制執行 CORS，跨來源請求可能被擋，需要時用 `--disable-features cors` 關閉。
- 平台限制：沒有原生 Windows 版，要在 WSL2 裡跑；Linux 執行檔連結 glibc（x86_64 需要 2.35、arm64 需要 2.38），Alpine 等 musl 系統要換 base image 或自行編譯；沒有 Android 版。
- AGPL-3.0：嵌入商業產品並對外提供服務時，要先評估授權影響；貢獻程式碼要簽 CLA。
- 預設開啟遙測，要設定 `LIGHTPANDA_DISABLE_TELEMETRY=true` 關閉。

**替代方案**

| 方案 | 差異 |
|---|---|
| Playwright／Puppeteer + Chromium | 相容性與功能最完整，支援截圖；資源成本高 |
| Browserless | 自架的 Chrome 池化服務，解決管理問題，沒解決資源問題 |
| jsdom、happy-dom | 純 JS 的 DOM 模擬，更輕，但不是真的瀏覽器，複雜網站容易失敗 |
| chromedp、rod | Go 的 CDP 客戶端，底層仍是 Chrome |
| Lightpanda Cloud | 官方託管服務，可選 Lightpanda 或 Chrome；需申請 API key（未實測） |

## 🛠️ 項目支援

- **安裝方式**：
  - Homebrew（`brew install lightpanda-io/browser/lightpanda`）、AUR（`lightpanda-nightly-bin`）、Nix flake。
  - 官方 Docker 映像 `lightpanda/browser`（amd64、arm64），預設開放 CDP port 9222。
  - GitHub 上有正式版與 nightly 執行檔，涵蓋 Linux 與 macOS 的 x86_64、aarch64；正式版另附 `.deb` 套件。
  - 自行建置需要 Zig 0.17.0、Rust，以及 cmake 等工具；先下載預編譯的 V8，可省下從原始碼編譯 V8 的時間。
- **文檔品質**：README 完整，官網另有 agent、MCP、PandaScript 的獨立文件；每天公開 WPT 結果。迭代快，文件與實際行為偶有落差（推論）。
- **社群活躍度**：
  - 上百名貢獻者，核心由公司團隊開發，提交非常頻繁。
  - 有 Discord 社群，issue 追蹤活躍。
- **授權條款**：AGPL-3.0，貢獻需簽 CLA。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 3 | CDP、BiDi、agent、MCP 都有；沒有渲染，Web API 仍在補 |
| 易用性 | 5 | 相容 CDP，既有腳本改一行連線端點即可 |
| 文檔品質 | 4 | README 與官網文件完整，但迭代快 |
| 社群活躍度 | 5 | 公司團隊維護，發版頻繁，貢獻者多 |
| 長期前景 | 4 | 已發布 1.0 並有商業託管服務支撐；AGPL 限制部分商業整合 |

- **推薦指數**：推薦。大量抓取 JS 網頁或替 AI agent 提供瀏覽能力時，值得優先評估；CDP 相容讓試用成本很低。正式導入前務必用自己的目標網站測相容性，需要截圖或視覺測試的場景仍要用 Chrome。
- **適合對象**：被 Chrome 資源成本困擾、需要大規模抓取 JS 網頁的團隊；正在建構 AI agent 網頁存取層、需要原生 MCP 的開發者。不適合需要截圖、視覺測試或要求完整 Web API 相容性的 E2E 測試。

## 🔗 參考來源

- [GitHub repo](https://github.com/lightpanda-io/browser)
- [README](https://github.com/lightpanda-io/browser#readme)
- [官方網站](https://lightpanda.io)
- [1.0.0 release notes](https://github.com/lightpanda-io/browser/releases/tag/1.0.0)
- [Benchmark 說明](https://github.com/lightpanda-io/demo/blob/main/BENCHMARKS.md#crawler-benchmark)
- [Web Platform Tests 結果](https://perf.lightpanda.io/wpt)
- [Agent 文件](https://lightpanda.io/docs/usage/agent)
- [MCP server 文件](https://lightpanda.io/docs/open-source/guides/mcp-server)
