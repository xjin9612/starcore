---
title: TrendRadar
summary: 聚合中國各大平台熱榜、RSS 與聯網搜尋，依關鍵字或 AI 篩選後推送到手機的熱點監控工具
discovered: 2026-11-29
repo: sansan0/TrendRadar
homepage: https://trendradar.sandev.cc/zh/
tags: [python, ai, automation, self-hosted, stable]
rating: 可參考
source: 其他
---
# TrendRadar

## 📌 項目簡介

TrendRadar 是熱點新聞與輿情監控工具：定時抓取微博、知乎、抖音、百度等平台的熱榜，加上 RSS 訂閱與聯網搜尋，依你設定的關鍵字或 AI 興趣描述篩選，再推送到企業微信、飛書、Telegram、Email 等管道。它要解決的是「刷各平台熱搜太花時間，又被演算法牽著走」，讓使用者只看關心的主題。AI 是選配：不接模型也能用關鍵字篩選；接了模型則能做 AI 篩選、翻譯、趨勢分析，還能透過 MCP 用自然語言查詢累積的新聞資料。專案 2025 年 4 月建立，版本已發展到 v6，以 git tag 標版本，不發 GitHub release。

## ✨ 主要功能

- **核心特色**：
  - 三種資料來源：平台熱榜（預設 11 個中國平台，可再增加）、RSS／Atom、聯網搜尋（v6.12.0 起，預設用 DeepSeek 搜尋 API）。
  - 關鍵字語法：必須詞 `+`、排除詞 `!`、數量限制 `@`、全域過濾、正規表示式；也可以改用自然語言描述興趣，交給 AI 分類打分。
  - 三種推送模式：當日彙總、當前榜單、只推新增內容；可依星期與時段排程，不同時段用不同篩選方式。
  - 趨勢追蹤：記錄每則新聞的排名變化與在榜時間，標出新上榜的話題，比較同一新聞在各平台的排名。
  - 推送管道：企業微信、個人微信方案、飛書、釘釘、Telegram、Email、ntfy、Bark、Slack 與通用 webhook。
  - 每次執行產生 HTML 報告，可部署到 GitHub Pages 或 Cloudflare Pages。
- **技術亮點**：
  - 核心是 Python；AI 功能透過 LiteLLM 介接，支援 DeepSeek、OpenAI、Gemini、Anthropic、本機 Ollama 等，可設定備用模型。
  - 獨立的 MCP server，讓 AI 客戶端查詢歷史熱榜、RSS 與搜尋紀錄，做趨勢與情感分析，也能把 AI 寫好的內容推送到各管道。
  - 線上視覺化設定編輯器（以 TypeScript 撰寫，GitHub 因此把主要語言標成 TypeScript），表單與設定檔雙向同步。
  - 儲存後端自動切換：Docker 與本機用 SQLite，GitHub Actions 用 S3 相容的遠端儲存（R2、OSS、COS 等）。
- **使用方式**：Docker 部署，或用 GitHub template 建立自己的 repo 交給 GitHub Actions 定時執行，也可以用 `uv` 在本機跑。編輯 `config.yaml` 填推送管道，在 `frequency_words.txt` 寫關鍵字即可開始。

## 🎯 使用場景

- **適用情況**：
  - 要追蹤中國網路輿論或特定品牌、產業在各平台熱搜的出現與排名變化。
  - 想用關鍵字自動過濾熱榜，只把相關新聞推送到手機或工作群組。
  - 想累積每天的熱點資料，事後用 AI 對話分析某個話題的熱度走勢。
- **目標用戶**：關注中國市場的投資者、自媒體與內容創作者、企業公關與品牌監測人員。
- **實際應用**：在 NAS 上用 Docker 跑 TrendRadar，關鍵字設成公司與競品名稱，用「只推新增」模式把新上榜的相關新聞推送到飛書群組，每晚附一份 AI 分析摘要。

## ⚖️ 優劣分析

**優點**

- 不需要 AI 也能用；關鍵字語法完整，成本可以壓到零。
- 推送管道與排程選項多，三種推送模式涵蓋「看全貌」與「只看新的」兩種需求。
- 排名軌跡與跨平台比較，是一般 RSS 工具沒有的熱榜專屬功能。
- 發展成熟：版本到 v6，更新日誌詳細，Docker 映像支援多架構。
- 文件完整：中英文 README、官方文件站與線上設定編輯器。

**限制**

- 熱榜資料來自第三方專案 newsnow 的公開 API。作者說明 newsnow 作者同意使用，但服務靠對方善意維持；可以自架 newsnow 並改 `api_url` 降低風險。
- 預設來源集中在中國平台，內容與介面以簡體中文為主；台灣或英文圈使用者主要能用的是 RSS、聯網搜尋與 AI 翻譯。
- GitHub Actions 部署每 7 天要手動執行一次「Check In」workflow，否則自動停止；沒設定遠端儲存時只能跑輕量模式，沒有增量推送與歷史紀錄。
- 設定項目多（主設定、時間線、關鍵字、搜尋主題、AI prompt 等多個檔案），上手比 Horizon 這類工具花時間，視覺化編輯器能減輕負擔。
- 核心幾乎由作者一人開發，貢獻者少。
- GPL-3.0：自己部署使用不受影響；修改後要散布，就得以 GPL-3.0 公開原始碼。

**替代方案**

- **Horizon**：定位最接近，差異如下。
  - Horizon 的來源偏重 Hacker News、Reddit、技術部落格等英文科技內容；TrendRadar 偏重中國平台熱榜。
  - Horizon 一定要接模型，每篇文章都經過模型評分，再補上網路背景與社群留言；TrendRadar 可以只靠關鍵字，AI 是加值功能。
  - TrendRadar 有排名趨勢追蹤、較多推送管道與更完整的 MCP 分析；Horizon 的每篇摘要較深入，profile 可依內容類型調整格式。
  - Horizon 是 MIT、較年輕（版本 0.1.0）；TrendRadar 是 GPL-3.0、發展較久。
- **newsnow**：TrendRadar 的資料來源本身，是即時瀏覽各平台熱榜的網頁，沒有篩選與推送（未實測）。

## 🛠️ 項目支援

- **安裝方式**：
  - 官方推薦 Docker：推送服務用 `wantcat/trendradar` 映像，MCP 分析服務用選配的 `wantcat/trendradar-mcp`。
  - GitHub Actions：用 template 建立 repo，在 Secrets 填推送管道與遠端儲存設定；要定期簽到。
  - 本機：需要 Python 3.12 以上，`uv sync` 後執行 `uv run python -m trendradar`；附 Windows 與 macOS 一鍵安裝腳本。
- **文檔品質**：README 極長，涵蓋每個功能的設定與範例，另有官方文件站、MCP 常見問題與英文版；資訊完整，但查特定設定要花時間找。
- **社群活躍度**：
  - 發版頻繁，最近一週仍有提交；使用者多，fork 數量龐大。
  - 交流管道是 GitHub Issues、QQ 群與作者的微信公眾號。
  - 作者在 README 提醒這是開源分享，不是商業產品的客服。
- **授權條款**：GPL-3.0。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 5 | 熱榜、RSS、搜尋、篩選、趨勢、推送、AI 分析都有 |
| 易用性 | 3 | 部署方式多，但設定檔多，GitHub Actions 要定期簽到 |
| 文檔品質 | 4 | 內容完整、有中英文；README 過長，不易查找 |
| 社群活躍度 | 4 | 更新頻繁、使用者多；開發集中在作者一人 |
| 長期前景 | 4 | 已持續發展一年半以上；熱榜資料依賴第三方 API |

- **推薦指數**：可參考。若要監測中國平台熱榜與輿情，它是功能最完整的選擇之一；但預設來源偏向中國平台，又依賴第三方 API，對以英文科技新聞為主的讀者，Horizon 或一般 RSS 工具較合適。
- **適合對象**：需要追蹤中國網路熱點、品牌輿情或產業動態，並希望自動推送到手機或工作群組的使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/sansan0/TrendRadar)
- [README](https://github.com/sansan0/TrendRadar#readme)
- [英文 README](https://github.com/sansan0/TrendRadar/blob/master/README-EN.md)
- [官方網站與文件](https://trendradar.sandev.cc/zh/)
- [線上設定編輯器](https://sansan0.github.io/TrendRadar/)
- [newsnow（熱榜資料來源）](https://github.com/ourongxing/newsnow)
- [Docker Hub：wantcat/trendradar](https://hub.docker.com/r/wantcat/trendradar)
