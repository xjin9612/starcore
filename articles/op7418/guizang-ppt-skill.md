---
title: Guizang PPT Skill
summary: AI agent 的網頁簡報 skill，產出單檔 HTML 翻頁簡報，含雜誌風與瑞士風模板
discovered: 2026-12-12
repo: op7418/guizang-ppt-skill
tags: [javascript, agent-skills, ai, design, template]
rating: 推薦
source: 社群
---
# Guizang PPT Skill

## 📌 項目簡介

Guizang PPT Skill 是一個 Agent Skill，讓 Claude Code、Codex 等 AI agent 產出橫向翻頁的網頁簡報。作者是中文 AI 社群的歸藏（op7418），內容來自他多場線下分享的實作經驗。產出是單一 HTML 檔，不是 `.pptx`，瀏覽器直接開啟就能演示。它要解決的問題是：請 AI 做簡報，常得到排版鬆散、風格不一的成品。作者的做法是把版式寫死：兩套視覺系統、預設主題色、具名版式，加上分級檢查清單與驗證腳本。README 稱它專治 AI 簡報的「廉價感」，這是主觀說法；實際機制是限制 agent 的自由度。

## ✨ 主要功能

- **核心特色**：
  - 兩套視覺系統。Style A 是電子雜誌風，適合敘事與觀點分享，有 10 種版面骨架與 5 套主題色。Style B 是瑞士國際主義風，適合產品、數據與方法論，登記 22 種鎖定版式與 4 套錨點色。
  - 瑞士風的正文頁只能從登記的版式中挑選，不允許 agent 臨時發明頁面結構。
  - 主題色只能從預設中選，不允許隨手寫色碼。給品牌色時，`scripts/gz-theme.mjs` 把它收斂到該風格允許的明度與彩度，對比度不達標就拒絕。
  - 內建演講者模式：按 `P` 開啟雙視窗，觀眾屏同步翻頁；有當前頁與下一頁預覽、結構化備注、計時、排練紀錄、雷射筆、圈選、黑屏與凍結。README 說明這些功能都在本機瀏覽器完成，不需要雲端服務。
  - 低效能模式：按 `B` 關閉 WebGL 與 canvas 動畫，退回靜態背景。
  - 在 Codex 環境可選擇用 GPT-Image 生成配圖，並依模板的圖片槽位比例插入。也能用同一套視覺規則產出公眾號、小紅書、視訊號等平台封面。
- **技術亮點**：
  - 需求澄清用 7 問清單：風格、受眾、時長、素材、圖片需求、主題色、硬約束。
  - `references/checklist.md` 把踩過的坑分成 P0 到 P3 四級，P0 必須全數通過。
  - 4 支 Node 腳本：瑞士風版式驗證、演講模式驗證、品牌主題生成、兩套模板的演講者 runtime 同步檢查。瑞士風驗證器做靜態檢查；能載入 Playwright 時再實際渲染，量測溢出、底部留白與標題間距。
  - GitHub Actions 只跑演講者 runtime 的同步檢查，擋下兩份模板的 CSS 與 JS 漂移。
- **使用方式**：安裝後用自然語言請 agent 做簡報，例如「基於這篇文章做一份瑞士風 PPT，7 頁左右，需要 2 到 3 張配圖」。agent 會複製模板、填內容、對照檢查清單自檢，交出 HTML 檔。

## 🎯 使用場景

- **適用情況**：
  - 線下分享、內部講話、產品發表、demo day 等以演講為主的場合。
  - 手上有長文或 Markdown，想快速轉成 6 到 10 頁的演講簡報。
  - 需要簡報、配圖與社群封面維持同一套視覺。
- **目標用戶**：用 Claude Code 或 Codex 準備演講的講者、內容創作者、產品經理。
- **實際應用**：把一篇產品分析文章交給 agent，以瑞士風克萊因藍主題產出 8 頁簡報。再請它補齊每頁的演講備注與計畫時長，用演講者模式排練。

README 也明列不適合的情境：大量表格數據、資訊密度高的培訓課件、需要多人協作編輯的簡報。

## ⚖️ 優劣分析

**優點**

- 產出是 HTML 文字檔，agent 能直接讀、改、驗證，比操作 `.pptx` 容易迭代。
- 版式與主題色鎖死，成品風格穩定；檢查清單與驗證腳本把常見排版錯誤具體化。
- 演講者模式完整，功能多數簡報軟體才有，且不依賴外部服務。
- 低效能模式與自動降解析度，照顧到現場電腦效能不足的情況。
- README 有簡體中文與英文兩版，安裝與觸發方式寫得清楚。

**限制**

- 不能匯出 `.pptx`。FAQ 明說核心交付是 HTML，需要 PPTX 只能把頁面當視覺稿另行轉換。
- 文件與模板不一致。issue #72 指出 `layouts-swiss.md` 列的關鍵 CSS class 有大量不存在於 `template-swiss.html`。2026-12-12 在 main 上重跑 issue 附的腳本，24 個版式（含 2 個預設停用的實驗版式）只有 6 個的關鍵類齊全，10 個一個都沒有。缺的類不會報錯，頁面會退回瀏覽器預設樣式。這對主打「鎖定版式」的瑞士風是實質問題，issue 截至查證時仍未關閉。
- 模板用 `unpkg.com/lucide@latest` 載入圖示，沒有固定版本，也沒有 SRI。上游更新可能改變圖示行為，CDN 遭竄改時也無防護。
- 字型從 Google Fonts 載入；離線開啟時圖示與字型會失效，現場無網路要先確認。動畫函式庫 Motion 先讀本機 `assets/motion.min.js`，失敗才改用固定版本的 jsDelivr。HTML 單獨寄出、不附 `assets/` 時會走 CDN。
- 配圖流程綁 Codex 的 GPT-Image；Claude Code 使用者要自己準備圖片。
- `SKILL.md` 約 44 KB，觸發後占用的 context 不小。
- 授權是 AGPL-3.0（見下方「授權條款」），商業使用前要評估。
- 主要由作者一人維護，開放中的 PR 累積不少。

**替代方案**

- **Marp、Slidev**：用 Markdown 寫簡報，適合工程師自己掌控內容與版控；沒有內建的設計規範與 agent 工作流。
- **reveal.js**：成熟的 HTML 簡報框架，外掛生態大；視覺要自己設計。
- **PowerPoint、Keynote 搭配 AI 功能**：能輸出 `.pptx`、多人協作；風格控制不如本專案嚴格。

## 🛠️ 項目支援

- **安裝方式**：
  - 一行指令：`npx skills add https://github.com/op7418/guizang-ppt-skill --skill guizang-ppt-skill`。
  - 手動：`git clone` 到 `~/.claude/skills/guizang-ppt-skill`，更新時 `git pull`。
  - 支援 Claude Code 與 Codex；Cursor 等能讀寫檔案、執行 shell 的 agent 可用；沒有檔案系統的一般聊天機器人不建議。
  - README 另列 360 安全龍蝦、Kimi work、Cola Skill 等平台的使用管道。
- **文檔品質**：README 詳盡，涵蓋使用流程、演講者模式、主題色、FAQ 與貢獻規則。references 有十幾份版式、元件、配圖與檢查清單文件。扣分點是上述版式文件與模板對不上。
- **社群活躍度**（2026-12-12 的數字）：
  - 31,241 stars、2,132 forks。
  - main 共 43 個 commit，最後一次推送在 2026-10-30。
  - GitHub 列出 3 位貢獻者，op7418 以外兩位各 1 個 commit。另有 32 個 commit 的作者帳號未連結 GitHub，可能是作者本人的另一個信箱，無法確認。
  - 只有一個 release：v1.1.0（2026-05-15），沒有附件。之後的演講者模式等功能只在 main 上。
  - 開放中的 issue 29 個、PR 25 個；已關閉的 issue 7 個。
  - README 列出 360 安全龍蝦、Kimi work、Cola Skill 金牌贊助與真格 Token Grant 支持。SPONSORS.md 寫明贊助資訊不寫入使用者產出的簡報。
- **授權條款**：AGPL-3.0。首版是 MIT，2026-05-28 改為 AGPL-3.0。授權沒有針對產出物的例外條款。AGPL 第 2 條說，程式的產出只有在內容本身構成受保護作品時才受授權約束；簡報的文字與圖片是使用者的內容，不會因此變成 AGPL。但產出的 HTML 內嵌模板的 CSS 與 JS，是否算衍生作品、公開散布時是否要附授權與原始碼，不確定。作者也沒有說明。商業或公開散布前建議自行評估，或向作者確認。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 兩套風格、演講者模式、配圖與封面都齊；無 PPTX，部分瑞士風版式缺樣式 |
| 易用性 | 4 | 一行安裝、自然語言操作；離線與配圖流程有前提 |
| 文檔品質 | 3 | README 與檢查清單詳盡，但版式文件與模板不一致 |
| 社群活躍度 | 4 | stars 與 forks 很高、有贊助；維護集中在作者，PR 積壓 |
| 長期前景 | 3 | 有贊助支撐；單人維護、release 落後 main，AGPL 影響採用 |

- **推薦程度**：推薦。用 AI agent 做演講簡報時，它的版式約束、檢查清單與演講者模式比自己寫提示詞完整很多，值得一試。但瑞士風版式文件與模板對不上，模板依賴未固定版本的 CDN，AGPL 對產出物的影響也不明確，所以不列為必備。
- **適合對象**：用 Claude Code 或 Codex 準備線下分享或產品發表的講者，以及重視簡報視覺、接受 HTML 交付的內容創作者。

## 🔗 參考來源

- [GitHub repo](https://github.com/op7418/guizang-ppt-skill)
- [README](https://github.com/op7418/guizang-ppt-skill#readme)
- [README（英文）](https://github.com/op7418/guizang-ppt-skill/blob/main/README.en.md)
- [SKILL.md](https://github.com/op7418/guizang-ppt-skill/blob/main/SKILL.md)
- [瑞士風版式文件 layouts-swiss.md](https://github.com/op7418/guizang-ppt-skill/blob/main/references/layouts-swiss.md)
- [檢查清單 checklist.md](https://github.com/op7418/guizang-ppt-skill/blob/main/references/checklist.md)
- [Issue #72：版式文件引用的類在模板中不存在](https://github.com/op7418/guizang-ppt-skill/issues/72)
- [SPONSORS.md](https://github.com/op7418/guizang-ppt-skill/blob/main/SPONSORS.md)
- [LICENSE](https://github.com/op7418/guizang-ppt-skill/blob/main/LICENSE)
- [Releases](https://github.com/op7418/guizang-ppt-skill/releases)
