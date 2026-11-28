---
title: Skills For Real Engineers
summary: Matt Pocock 的 agent skills，把拷問需求、TDD、除錯、code review 寫成可組合的流程
discovered: 2026-09-06
repo: mattpocock/skills
homepage: https://aihero.dev/skills
tags: [multi-lang, agent-skills, ai, dev-tools, resources]
rating: 推薦
source: 其他
---
# Skills For Real Engineers

## 📌 項目簡介

這是 TypeScript 講師 Matt Pocock 公開的 agent skills，來自他自己的 `.agents` 目錄，可用在 Claude Code、Codex、GitHub Copilot、Gemini CLI 等工具。README 的立場是反對 GSD、BMAD、Spec-Kit 這類「接管整個流程」的框架：這些 skill 刻意做得小、好改、可以組合。它針對 coding agent 的四種常見失敗：沒做你要的、太囉唆、程式跑不動、程式碼越寫越亂，分別用拷問需求、共用詞彙表、TDD 與除錯迴圈、深模組設計來處理。價值在於把資深工程判斷寫成可重複的流程，而不是一般的 prompt 合集。

## ✨ 主要功能

- **核心特色**：
  - 依「誰能呼叫」分兩層。user-invoked skill 只能由人打斜線指令觸發，負責編排；model-invoked skill 人或 agent 都能觸發，存放可重用的紀律。user-invoked 可以呼叫 model-invoked，但不能呼叫另一個 user-invoked。
  - Engineering 類涵蓋從想法到上線的主流程：`/grill-with-docs` 拷問需求並維護詞彙表、`/to-spec` 把對話整理成 spec、`/to-tickets` 拆成垂直切片的票、`/implement` 依票實作，收尾跑 `code-review`。另有 `/triage`、`/wayfinder`（超過單一 session 的大型工作）、`/improve-codebase-architecture` 等。
  - Productivity 類與程式無關：`/grill-me`、`/handoff`（壓縮對話給下一個 agent 接手）、`/teach`（跨 session 的教學工作區）、`/to-questionnaire`、`/wait-what`。
  - `misc/` 與 `in-progress/` 放不進 plugin 的 skill，例如用 PreToolUse hook 擋危險 git 指令的 `git-guardrails-claude-code`。
- **技術亮點**：
  - Router skill 極短，例如 `grill-me` 只轉呼叫 `grilling`；同一段紀律只寫一份，集中在 model-invoked 的原語裡。
  - 漸進揭露：長內容拆成同目錄的參考檔（例如 `tdd/tests.md`、`tdd/mocking.md`），需要時才載入。單一 SKILL.md 多在一百多行以內。
  - 每個 skill 目錄附 `agents/openai.yaml`，user-invoked 的 skill 在其中關閉隱式呼叫，讓 Codex 與 Claude Code 維持相同的呼叫規則。
- **使用方式**：裝好後先在每個 repo 跑一次 `/setup-matt-pocock-skills`，設定 issue tracker（GitHub、GitLab、本機檔案或其他）、triage 標籤與文件存放位置，之後依情境呼叫各個 skill；不知道該用哪個時，問 `/ask-matt`。
- **最值得細讀的內容**：
  - **`diagnosing-bugs` 的第一階段**：skill 明講「這一階段就是整個 skill」。先建出一個會因為這個 bug 而變紅的回饋迴圈，並依序列出十種建法：失敗測試、curl 腳本、CLI 比對 snapshot、headless browser、重放 trace、拋棄式 harness、property/fuzz、bisect harness、差異比對，最後才是人在迴路的腳本。完成條件像 checklist：一條已經實際跑過的指令，要能抓到這個 bug、結果確定、秒級、可無人值守。還沒有這條指令就開始讀程式碼建立理論，skill 要求立刻停下。不確定性 bug 的目標是提高重現率：50% 可以除錯，1% 不行。
  - **`codebase-design` 的詞彙表**：強制使用固定術語，禁用 component、service、API、boundary（boundary 與 DDD 的 bounded context 撞名）。Depth 定義為「介面上的槓桿」，刻意不用 Ousterhout 的「實作行數 ÷ 介面行數」，因為那會獎勵把實作寫肥。刪除測試：想像刪掉這個模組，複雜度消失代表它只是 pass-through，複雜度散到各呼叫端代表它有存在價值。只有一個 adapter 的 seam 是假想的，兩個才是真的。
  - **`code-review` 的雙軸設計**：Standards 軸（是否符合 repo 的規範）與 Spec 軸（是否照票實作）由兩個平行子 agent 各自審查。合併排序會讓一軸掩蓋另一軸，所以刻意不給總排名，只各自列出最嚴重的一項。Standards 軸內建 Fowler《Refactoring》第三章的 code smell 基線，但 repo 寫明的規範永遠優先，基線只當判斷題，工具能擋的一律略過。
  - **`tdd` 的 seam 紀律與反模式**：只在事先與人議定的 seam 寫測試，讓測試力氣落在關鍵路徑。反模式包括：測到實作細節；同義反覆（用與程式相同的算法算期望值，例如 `expect(add(a, b)).toBe(a + b)`，永遠會過）；水平切片（先寫完所有測試再寫實作，測到的是想像中的行為）。重構不在 red-green 迴圈內，屬於 review 階段。
  - **`grilling` 的決策樹與 frontier**：把待決事項建成決策樹，frontier 是前置條件都已定案、現在就能問的決策。一輪問完整個 frontier，每題附建議答案，再等回答後重算。分工原則是「找事實是 agent 的工作，做決定才是人的工作」：需要環境資訊時派子 agent 去查，不拿來問人，也不阻塞其他問題。
  - **`writing-for-agents` 的三個概念**：context pointer（skill 的 description、AGENTS.md 裡指向某文件的那一行）決定 agent 會不會去讀那份材料，重要材料沒被讀到是措辭問題，先改措辭。context load 是常駐材料每回合的成本；cognitive load 是人要記得有哪些文件，它不是要壓到最低的成本，而是人保有主導權的代價。資訊階梯依分支決定內容放哪：每條分支都要的就寫在檔內，只有部分分支會用到的推到獨立檔案。失敗模式叫 sprawl：文件太長本身就會稀釋注意力。
  - **`to-tickets` 的 expand–contract**：改欄位名這類「wide refactor」無法用垂直切片保持 CI 綠，做法是先 expand（新舊形式並存），依影響範圍分批遷移，最後 contract 刪掉舊形式。

## 🎯 使用場景

- **適用情況**：
  - 用 coding agent 開發正式產品，想讓需求對齊、測試與 review 有固定流程。
  - 想替團隊建立共用詞彙表（`GLOSSARY.md`）與 ADR，讓 agent 用一致的術語命名與溝通。
  - 寫自己的 skill、CLAUDE.md 或 AGENTS.md，需要好的範本與寫作原則。
- **目標用戶**：重視軟體設計與測試、不想「vibe coding」的工程師；維護 agent 指令檔的團隊。
- **實際應用**：
  - 每次動手前用 `/grill-with-docs` 對齊需求，再用 `/to-spec`、`/to-tickets` 把結果放進 GitHub Issues。
  - 只取 `diagnosing-bugs`、`codebase-design`、`writing-for-agents` 三份，這三份與 repo 慣例綁得最少，可以直接讀或抄進自己的設定。

## ⚖️ 優劣分析

**優點**

- 方法論密度高，引用 The Pragmatic Programmer、Domain-Driven Design、A Philosophy of Software Design 等經典，並寫成可執行的步驟與完成條件。
- 每個 skill 小而專一，原語共用、router 極短，好讀也好改。
- 支援多種 agent 工具，Claude Code、Codex、Copilot 都能以 plugin 安裝並自動更新。
- 維護活躍：作者持續調整措辭與流程，用 changeset 管理版本。
- MIT 授權。

**限制**

- 多數 engineering skill 綁 issue tracker：`/to-spec`、`/to-tickets`、`/triage`、`/wayfinder` 都假設已跑過 `/setup-matt-pocock-skills`。不採用這套 tracker 慣例，這幾個會失去大半價值。
- 另一部分價值綁 `GLOSSARY.md` 與 ADR：`tdd`、`diagnosing-bugs`、`to-spec` 等都假設專案有領域詞彙表與 ADR。沒有這兩樣，剩下的是寫得不錯的 prompt。
- 用 plugin 安裝拿不到 `misc/` 與 `in-progress/` 的 skill，要用 `npx skills@latest add` 以檔案方式安裝。兩種方式不能並存，否則每個 skill 會有兩份。
- 沒有 eval 或 benchmark，星數反映的是傳播度，不是實測效果。
- 變動頻繁：skill 會改名、搬移或直接刪除（`deprecated/` 是空的，退役的 skill 直接刪掉），例如詞彙表檔名已從 `CONTEXT.md` 改為 `GLOSSARY.md`。用檔案安裝時要自己追更新。
- 全英文，術語與流程偏 Matt Pocock 個人的工作方式。

**替代方案**

- **Spec Kit、BMAD Method、GSD**：接管整個開發流程的框架，README 明確把自己定位成它們的反面（未實測）。
- **obra/superpowers**：同樣是工作流程類 skill 集合（未實測）。
- **anthropics/skills**：Anthropic 官方 skills，偏文件處理等通用能力，工程流程較少。

## 🛠️ 項目支援

- **安裝方式**：
  - Claude Code：`claude plugin install mattpocock-skills@claude-plugins-official`，預設自動更新。
  - Codex、GitHub Copilot 先加入作者的 marketplace 再安裝 plugin；Gemini CLI 用 `gemini skills install` 分別裝 engineering 與 productivity。
  - 其他工具（Cursor、OpenCode、Windsurf 等）或想自己改檔案：`npx skills@latest add mattpocock/skills`，手動更新。
- **文檔品質**：README 先講要解決的問題再列 skill，每個 skill 附一句說明；官網 aihero.dev/skills 有分類導覽與版本紀錄。repo 另有 `CLAUDE.md`、`SCOPE.md`、`GLOSSARY.md` 說明維護規則。
- **社群活躍度**：
  - 由作者主導，commit 幾乎都來自作者本人，最近合併的 PR 都是作者自己開的。
  - open issue 數量多，作者另有電子報通知更新。
- **授權條款**：MIT。

## 📊 評估總結

| 面向 | 分數 | 理由 |
|---|:-:|---|
| 功能完整度 | 4 | 從需求到 review 的主流程齊全；部分 skill 綁 tracker 與詞彙表 |
| 易用性 | 4 | 各工具都能一行安裝；要先跑 setup 並接受作者的慣例 |
| 文檔品質 | 4 | README 說清楚為什麼與怎麼用；個別 skill 細節要讀原檔 |
| 社群活躍度 | 4 | 作者持續更新、發版；外部貢獻少 |
| 長期前景 | 4 | 作者每天在用並持續改進；改動頻繁，無效果評測 |

- **推薦指數**：推薦。少數把工程紀律寫成可執行流程的 skill 集合，就算不採用整套，`diagnosing-bugs`、`codebase-design`、`writing-for-agents` 也值得直接讀；要整套導入，得先接受它的 issue tracker 與詞彙表慣例。
- **適合對象**：用 coding agent 做正式開發、重視測試與設計的工程師，以及在寫 skill 或 agent 指令檔的人。

## 🔗 參考來源

- [GitHub repo](https://github.com/mattpocock/skills)
- [README](https://github.com/mattpocock/skills#readme)
- [官方網站](https://aihero.dev/skills)
- [diagnosing-bugs SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/engineering/diagnosing-bugs/SKILL.md)
- [codebase-design SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/engineering/codebase-design/SKILL.md)
- [code-review SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/engineering/code-review/SKILL.md)
- [tdd SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/engineering/tdd/SKILL.md)
- [grilling SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md)
- [writing-for-agents SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/productivity/writing-for-agents/SKILL.md)
- [to-tickets SKILL.md](https://github.com/mattpocock/skills/blob/main/skills/engineering/to-tickets/SKILL.md)
- [plugin.json（plugin 收錄的 skill）](https://github.com/mattpocock/skills/blob/main/.claude-plugin/plugin.json)
