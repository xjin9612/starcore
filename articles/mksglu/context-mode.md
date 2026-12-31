---
title: Context Mode
summary: 把工具輸出留在本機 SQLite、只回傳所需片段的 coding agent plugin，減少 context 用量
discovered: 2026-12-22
repo: mksglu/context-mode
homepage: https://contextmode.ai/engine
tags: [nodejs, dev-tools, ai]
rating: 參考
source: 社群
---
# Context Mode

## 📌 項目簡介

Context Mode 是給 coding agent 用的本機 plugin，處理工具輸出塞滿 context window 的問題。agent 讀大檔、跑測試或抓網頁時，它把完整輸出存進本機的 SQLite 索引，只把需要的部分交給 agent，之後可以用關鍵字找回來。對話被壓縮後，它也能用一份小快照接續先前的工作。支援 Claude Code、Codex、Gemini CLI、Copilot CLI、OpenCode 等 11 種 agent。plugin 可免費使用，採 source-available 授權，不是 OSI 定義的開源。

## ✨ 主要功能

- **核心特色**：
  - 以程式取代閱讀：agent 用 `ctx_execute` 寫一小段程式處理資料，只有程式印出的結果進入 context。
  - 索引與搜尋：`ctx_index` 收錄檔案或網頁，`ctx_search` 以全文檢索取回片段。
  - 自動攔截：hook 會擋下過大的整檔讀取、WebFetch 與 `curl` 等呼叫，並告訴 agent 該改用哪個工具。指定行數範圍的讀取不受影響。
  - 接續對話：壓縮前存下不超過 2,048 B 的快照，之後用 `ctx_resume` 讀回。
  - `/ctx-stats` 顯示省下的用量，`/ctx-doctor` 檢查安裝狀態。
- **技術亮點**：
  - 使用 SQLite FTS5 全文檢索，每個專案一個資料庫，存放在 `~/.context-mode`。
  - 沒有 telemetry。README 逐項列出會用到網路的情況，並以測試檢查原始碼有沒有新增網路呼叫。
  - benchmark 附輸入檔與重跑指令，可在自己的電腦重現。
- **使用方式**：以各 agent 自己的 plugin 指令安裝，重新啟動後執行 `/ctx-doctor`，之後由 hook 自動導向，平常不需要手動操作。

### 如何看待「省 99.4%」

- 這個數字只計算原始輸出在 10 KB 以上的 36 個案例，取中位數。
- 它量的是單次工具輸出的位元組數，token 以「位元組除以 4」估算，不等於帳單減少 99%。
- 搜尋類的回覆要帶回原文，節省中位數是 77.2%。輸入很小時，用量可能反而增加。
- 這組測試不衡量 agent 的答案是否正確或任務是否完成。摘要漏掉重點時，agent 要再搜尋一次。

## 🎯 使用場景

- **適用情況**：
  - 常處理大量紀錄、測試輸出、API 回應或長網頁。
  - 單一 session 很長，經常觸發 context 壓縮。
  - 使用多個輸出很大的 MCP 工具，例如瀏覽器快照。
- **目標用戶**：重度使用 coding agent，而且能自行評估本機安全設定的開發者。
- **實際應用**：
  - 在數千行的系統紀錄中統計錯誤來源，只取回統計結果。
  - 把框架文件的網頁收進索引，需要時查特定段落。

輸出多半很小，或以短 session 為主時，效益有限。

## ⚖️ 優劣分析

**優點**

- 解決的問題明確，安裝後大多自動運作。
- 資料留在本機，網路行為寫得清楚。
- 支援的 agent 多，CI 在 Linux、macOS 與 Windows 測試安裝流程。
- 維護積極，issue 中的安全回報多半在後續版本修正。

**限制**

- 「sandbox」指的是輸出不進 context，不是系統隔離。`ctx_execute` 的程式以使用者自己的權限執行，能存取檔案與網路。
- 可能繞過 agent 的權限規則：曾有回報指出，用 Python 可讀到被 deny 規則保護的檔案，已在 2.2.5 版修正。README 說明，執行時才組出來的指令仍不在檢查範圍內。
- 會擷取的資料範圍廣：提示詞與 MCP 工具的結果也會寫入本機資料庫。排除特定工具或提示詞的設定仍是未關閉的功能請求，處理客戶資料前要先評估。
- 資料庫可能變得很大：有人回報單一專案 22 天累積到 1.2 GB，並出現 hook 逾時。索引內容有清理機制，但另有使用者查證原始碼後指出，事件紀錄不在清理範圍。
- hook 會改變 agent 原本的讀檔與抓網頁行為，關閉 WebFetch 攔截的設定仍是未關閉的功能請求。
- 需要 Node.js 24.15 以上，Windows 另需 Git for Windows。

**替代方案**

- **agent 內建的做法**：指定行數讀檔、用 `grep` 或 `jq` 先過濾，或交給 subagent 回傳摘要。不需安裝，但要靠 agent 自律。
- **Context Mode Gateway**：同一作者的付費雲端服務，範圍擴大到整段對話與跨 agent 記憶。使用時請求會經過它的伺服器，與只在本機運作的 plugin 是不同產品。

## 🛠️ 項目支援

- **安裝方式**：
  - Claude Code：先執行 `claude plugin marketplace add mksglu/context-mode`，再執行 `claude plugin install context-mode@context-mode`。
  - 其他 agent：README 逐一列出安裝、更新、檢查與移除指令，也可以用 `npm i -g context-mode` 後執行 `context-mode setup`。
  - 移除 plugin 後，`~/.context-mode` 的資料會留在本機。
- **文檔品質**：README 詳細，涵蓋安裝、運作流程、安全與 benchmark；篇幅很長，plugin 與付費 Gateway 的內容放在一起，閱讀時要分清楚。
- **社群活躍度**：
  - 2026 年 2 月建立，約 4.4 萬 stars。
  - 更新密集，12 月下旬幾乎每隔幾天就有新版本。
  - 貢獻者超過 100 人，但提交大多來自作者。
- **授權條款**：Elastic License 2.0。可免費用於個人與公司內部，也能修改與散布；不能把它當成託管服務提供給第三方，也不能移除授權聲明或繞過授權金鑰功能。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 攔截、索引、搜尋與接續對話齊全；缺排除擷取的設定 |
| 易用性 | 3 | 安裝簡單；會改變 agent 行為，還要顧及權限與磁碟用量 |
| 文檔品質 | 4 | 內容詳盡、限制有寫明；篇幅長，並包含付費服務的說明 |
| 社群活躍度 | 4 | 更新快、回應積極，但集中在作者一人 |
| 長期前景 | 3 | 有商業服務支撐；agent 內建的 context 管理進步後，需求可能下降 |

- **推薦程度**：參考。經常處理大量輸出的長 session 值得試用；導入前要先接受它以自己的權限執行程式，並把提示詞與工具結果存在本機。
- **適合對象**：常因大量工具輸出耗盡 context，且專案不含敏感資料的重度 agent 使用者。

## 🔗 參考來源

- [GitHub repo](https://github.com/mksglu/context-mode)
- [README](https://github.com/mksglu/context-mode#readme)
- [官方網站](https://contextmode.ai/engine)
- [安裝說明](https://github.com/mksglu/context-mode/blob/main/docs/install/README.md)
- [Benchmark 方法](https://github.com/mksglu/context-mode/blob/main/bench/README.md)
- [LICENSE](https://github.com/mksglu/context-mode/blob/main/LICENSE)
- [deny 規則繞過（issue 1433）](https://github.com/mksglu/context-mode/issues/1433)
- [資料庫成長與保留設定（issue 1424）](https://github.com/mksglu/context-mode/issues/1424)
- [排除擷取內容的設定（issue 1469）](https://github.com/mksglu/context-mode/issues/1469)
- [關閉 WebFetch 攔截的設定（issue 1336）](https://github.com/mksglu/context-mode/issues/1336)
