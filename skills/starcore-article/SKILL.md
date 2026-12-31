---
name: starcore-article
description: 當使用者丟來 GitHub repo 連結，要寫成 starcore 收藏文章時使用：實地查看 repo，依固定欄位、七段大綱與 Tag 總綱產出一個 md 檔。
---

# starcore 收藏文章

<!-- 這個檔案放在 starcore repo 的 skills/starcore-article/SKILL.md，是唯一的來源。
     「推薦程度」「來源」「Tag 總綱」三段由 tools/sync_skill.py 從 tags.toml 產生，不要手改。 -->

使用者丟來 GitHub repo（可附來源，例如社群貼文或 starstrata），依本模板產出一篇收藏文章，存成 md 檔交付。一個 repo 一篇。

## 流程

1. **實地查看**：打開 repo 頁面與 README，讀實際內容與數字，不只靠記憶或轉貼文案。
2. **查基本面**：stars、最近更新、release、授權、貢獻者數、是否已封存。數字與授權要查證，不確定就寫「不確定」。
3. **查證宣稱**：README 或轉貼的數字、benchmark 與實際對照，標出測試條件。
4. **依下方大綱撰寫**，選 tag、給推薦程度。
5. **交付檔案**：路徑 `articles/<owner>/<name>.md`，owner 與 name 照 GitHub 原樣（保留大小寫）。檔案以 `<name>.md` 交付時，在回覆裡寫出完整路徑。
   同一個 repo（不分大小寫）只能有一篇；使用者說已有文章時，改寫那一篇，不另開新檔。

## 檔案開頭的欄位（必填，網站靠它篩選與排序）

```yaml
---
title: 項目名稱
summary: 一句話描述，60 字元以內，顯示在收藏文章頁的卡片與列表
discovered: 2026-11-25          # 發現日期，預設撰寫當天
repo: owner/name
homepage: https://example.com   # 官方網站，沒有就省略這一行
tags: [react, ui-components, frontend, production]
rating: 推薦                    # 見下方「推薦程度」
source: 社群                    # 見下方「來源」
source_url: https://…          # 來源網址，沒有就省略這一行
---
```

- `tags` 不加 `#`，全部小寫，只能用下方 Tag 總綱裡的標籤。
- 欄位照上面的寫法，不要多加欄位。`homepage` 與 `source_url` 填入以 `https://` 開頭的完整網址。網址須有主機名稱，不能含空白。
- 值直接寫，不加引號：寫 `title: Demo: tool`，不寫 `title: "Demo: tool"`。
- `title` 100 字元、`summary` 60 字元以內，中英文與標點都算一個字元。`title` 與 `summary` 的值裡不要有「空白 + `#`」，它會被當成註解；例如寫 `C#`，不寫 `C #`。
- 基本資訊表格（日期、GitHub、官網、標籤）由網站依這些欄位產生，內文不要再寫。

<!-- sync:start ratings -->
## 推薦程度

欄位 `rating` 擇一，由高到低：

| 值 | 意思 |
|---|---|
| 必備 | 同類首選，建議直接導入 |
| 推薦 | 值得一試，適合多數情境 |
| 參考 | 特定情境有用，或當作替代方案 |
| 觀望 | 有潛力但還不成熟，或有疑慮 |
<!-- sync:end ratings -->

<!-- sync:start sources -->
## 來源

欄位 `source` 擇一：社群、starstrata、其他。
<!-- sync:end sources -->

## 內文大綱（標題照寫）

欄位之後先寫 `# 項目名稱`，再依序寫：

1. `## 📌 項目簡介`：一段話說明項目是什麼、解決什麼問題、主要特色。
2. `## ✨ 主要功能`：**核心特色**、**技術亮點**、**使用方式**。
3. `## 🎯 使用場景`：**適用情況**、**目標用戶**、**實際應用**。
4. `## ⚖️ 優劣分析`：**優點**、**限制**、**替代方案**（有就寫）。
5. `## 🛠️ 項目支援`：**安裝方式**、**文檔品質**、**社群活躍度**、**授權條款**。
6. `## 📊 評估總結`：
   - **評分表格**：面向固定為「功能完整度、易用性、文檔品質、社群活躍度、長期前景」，各 1 到 5 分，附一句理由。表頭寫 `| 面向 | 分數 | 理由 |`，分隔列寫 `|---|:-:|---|`。
   - **推薦程度**：寫出與欄位 `rating` 相同的值，並說明理由。
   - **適合對象**：最適合的使用者類型。
7. `## 🔗 參考來源`：實際查看的連結，markdown 連結清單。

### 依項目性質調整重點

- 工具類：解決什麼問題、與類似工具的差異、安裝與使用難易度。
- 框架／庫：技術特色、學習曲線與文檔、生態系支援。
- 實驗性：創新點與潛力、成熟度與穩定性、適合學習或研究。

### 寫作注意

- 內文的外部連結請寫完整網址。引用 repo 裡的文件時，請貼上文件的 GitHub 網址。不要用 `README.md` 等相對路徑。頁內連結可用 `#段落`。
- 避免：過於技術性的細節、個人使用狀況追蹤、過長的程式碼範例、重複資訊。
- 重點：項目的獨特價值、實際使用場景、長期發展前景、社群支援狀況。
- 繁體中文，簡潔直接；推論與事實分開，不確定就寫不確定。
- 語氣中立，尊重作者：批評只寫可查證的事實與對使用者的影響。不猜測個人，不轉述未查證的傳聞；稱呼作者用 GitHub 帳號。不用「自稱」「承認」「只是……」等帶貶意的說法，改寫成「由某某提出」「官方說明」。
- 內文不要放 HTML 標籤，網站會把它當成一般文字原樣顯示。
- 內文不放圖片，有圖片時網站建置失敗。

<!-- sync:start tags -->
## Tag 總綱

### 規則（必須遵守）

1. 每篇至少包含一個「程式語言 & 框架」標籤。
2. 每篇 3 到 5 個標籤。
3. 「項目類型」為選填，依項目性質選用。
4. 還不穩定時才加「專案狀態」標籤；穩定可用的項目不加。
5. 「Trending」與「已封存」由網站自動判斷，不要寫進 tags。
6. `favorites`、`tested` 只在使用者明確指定時才加。

### 程式語言 & 框架（至少選一個）

| 標籤 | 說明 |
|---|---|
| `javascript` | JavaScript 生態 |
| `typescript` | TypeScript 相關 |
| `react` | React 生態系 |
| `vue` | Vue.js 生態系 |
| `nodejs` | Node.js 相關 |
| `python` | Python 生態 |
| `golang` | Go 語言 |
| `rust` | Rust 語言 |
| `csharp` | C# / .NET 生態 |
| `cpp` | C/C++ 語言 |
| `java` | Java 生態 |
| `swift` | Swift 語言 |
| `multi-lang` | 多語言／語言無關 |

### 項目類型

| 標籤 | 說明 |
|---|---|
| `dev-tools` | 開發者日常工具 |
| `cli-tools` | 命令列工具 |
| `ide-extensions` | IDE 擴充套件 |
| `build-tools` | 建置工具 |
| `code-quality` | 程式碼品質 |
| `debugging` | 除錯工具 |
| `ui-components` | UI 元件庫 |
| `framework` | 框架 |
| `api` | API 相關 |
| `database` | 資料庫相關 |
| `agent-skills` | AI agent 的 skill、提示詞與設定集 |
| `resources` | 資源清單 |

### 領域分類

| 標籤 | 說明 |
|---|---|
| `frontend` | 前端開發 |
| `backend` | 後端開發 |
| `fullstack` | 全端開發 |
| `mobile` | 移動開發 |
| `desktop` | 桌面應用 |
| `devops` | DevOps |
| `security` | 資訊安全 |
| `ai` | 人工智慧 |
| `data` | 資料相關 |
| `design` | 設計相關 |

### 專案狀態

| 標籤 | 說明 |
|---|---|
| `beta` | 測試版本 |
| `experimental` | 實驗性 |

### 使用目的

| 標籤 | 說明 |
|---|---|
| `learning` | 學習用途 |
| `production` | 生產環境 |
| `template` | 模板／樣板 |

### 特殊標記

| 標籤 | 說明 |
|---|---|
| `self-hosted` | 可自架 |
| `favorites` | 個人最愛 |
| `tested` | 已親自驗證 |
| `automation` | 自動化相關 |
<!-- sync:end tags -->
