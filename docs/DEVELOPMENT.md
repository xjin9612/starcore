# 開發說明

本文件說明開發環境、文章格式、網站資料與建置流程。使用方式見 [README](../README.zh-TW.md)。

## 開發環境

需要 Python 3.14 以上與 [uv](https://docs.astral.sh/uv/)，以及 Node.js。`tests/test_i18n.py` 用 `node` 讀取 `web/i18n.js`，不需要 npm 套件。

```sh
uv sync --locked
```

提交前四項檢查都要通過，與 CI 相同：

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

改了 `tags.toml` 時，先更新 skill 再提交：

```sh
uv run python tools/sync_skill.py
```

## 相依套件

- 直接相依寫在 `pyproject.toml`，版本鎖定在 `uv.lock`，兩者都進版控。
- 執行期只有一個外部相依：markdown-it-py，用來把文章轉成 HTML。開發用的工具放在 `dev` 相依群組。
- 修改相依後執行 `uv lock`，再執行 `uv sync`。CI 用 `uv sync --locked`，`uv.lock` 與 `pyproject.toml` 不一致時失敗。

## 測試規則

- 測試不連網路。
- 測試用的資料放在 `tests/fixtures/`：
  - `articles/`：10 篇示意文章，由 `make_samples.py` 產生。`tests/test_build.py` 檢查兩者一致，改文章時改產生器再重新產生。
  - `repo_meta.json`：示意文章的 repo 資訊。
- 示意文章只放在 `tests/fixtures/`，不放進 `articles/`。

## repo 結構

```
articles/<owner>/<name>.md        文章，一個 repo 一篇
tags.toml                          詞彙清單：推薦程度、來源、標籤（唯一的來源）
skills/starcore-article/SKILL.md   產出文章用的 skill（唯一的來源，修改後重新上傳到 claude.ai）
tools/sync_skill.py                從 tags.toml 更新 skill
src/starcore/                      建置程式
web/                               前端
assets/                            icon.svg、icon.png、social-preview.svg、social-preview.png
tests/                             pytest；tests/e2e/ 是瀏覽器測試
```

## 單一來源

| 內容 | 唯一的來源 | 由它產生或驗證 |
|---|---|---|
| 推薦程度、來源、標籤 | `tags.toml` | skill 的三段（`tools/sync_skill.py`）、文章驗證、`data/tags.json` |
| 文章格式 | `skills/starcore-article/SKILL.md` | 建置時的欄位驗證規則與它一致 |
| 文章內容 | `articles/` | `data/articles.json`、`data/articles/<owner>/<name>.json` |

- skill 裡 `<!-- sync:start X -->` 到 `<!-- sync:end X -->` 之間的內容由 `tools/sync_skill.py` 產生，不手改。CI 執行 `sync_skill.py --check`，不一致時失敗。
- skill 改了之後，從 repo 下載 SKILL.md 上傳到 claude.ai 更新。claude.ai 上的副本不手改。
- `tags.toml` 格式不對時建置失敗：缺欄位、key 或 label 重複、同一個標籤出現在兩個分類、沒有 `required` 分類。

## 文章格式

檔案開頭的欄位（skill 的寫法）：

| 欄位 | 必填 | 規則 |
|---|---|---|
| `title` | 是 | 項目名稱 |
| `summary` | 是 | 一句話，60 字以內，顯示在列表卡片 |
| `discovered` | 是 | `YYYY-MM-DD` |
| `repo` | 是 | `owner/name`，必須與檔案路徑 `articles/<owner>/<name>.md` 完全相同 |
| `tags` | 是 | `[a, b, c]`，3 到 5 個，只能用 `tags.toml` 的標籤，必須有一個 `required` 分類（程式語言 & 框架）的標籤，不可重複 |
| `rating` | 是 | `tags.toml` 的 `ratings[].label` 之一（必備／推薦／可參考／觀望） |
| `source` | 是 | `tags.toml` 的 `sources[].label` 之一（社群／starstrata／其他） |
| `homepage` | 否 | `https://` 開頭 |
| `source_url` | 否 | `https://` 開頭 |

- 欄位區只支援 `key: value`、`key: [a, b]` 與行尾 ` # 註解`（空白加 `#`；網址裡的 `/#/` 不算註解）。不引入 YAML 套件。
- `tags` 以外的欄位不能寫成清單。
- 檔案路徑的 owner 與 name 只能用英數、`_`、`.`、`-`。`articles/` 底下其他層級的 `.md` 視為錯誤。
- 不認得的欄位、缺欄位、值不合規則：建置失敗（結束碼 2），列出每篇的每個錯誤。同一個 repo（不分大小寫）有兩篇也失敗。
- 標籤不在清單裡時，訊息寫明「先加進 tags.toml」。不做「只警告」的模式，避免篩選出現沒有分類的標籤。
- 內文第一個 `#` 標題不輸出（頁面另外顯示），其他標題各下移一級（`##` → `h3`），讓頁面的 `h2` 是文章標題。

## 內文轉 HTML

- 用 markdown-it-py，preset `commonmark` 加上 `table`；`html` 關閉，文章裡的 HTML 標籤只會顯示成文字。
- 外部連結（`http://`、`https://`）加 `target="_blank" rel="noopener noreferrer"`。
- 每個 `##` 段落產生 `id` 與目錄項目 `{ id, text }`：
  - `text` 是標題的純文字，不含 `**`、反引號等標記。
  - `id` 去掉開頭的 emoji 與符號，重複時加 `-2`、`-3`；去掉後是空字串時用 `section`。
- 表格包一層 `<div class="md-table-wrap">`，窄螢幕可以水平捲動。

## repo 資訊

GitHub Actions 每天抓一次每篇文章的 repo 資訊，存成 `repo_meta.json`（commit 進 repo，與 starstrata 的資料一樣可追溯）：

```json
{ "owner/name": { "stars": 33216, "language": "C", "license": "BSD-2-Clause", "pushed_at": "2026-11-24", "archived": false, "fetched_at": "2026-11-25T00:10:00+00:00" } }
```

- 用 GraphQL 一次查多個 repo；查不到（改名、轉私人、刪除）時寫 `{ "missing": true, "fetched_at": … }`，網站顯示「目前查不到這個 repo 的資訊」。
- repo 改名時 GitHub 會轉址；查到的 `nameWithOwner` 與文章的 `repo` 不同時，記一行警告，提醒作者更新文章路徑。
- `license` 用 SPDX 代碼，沒有時為 `null`。
- 文章在 `repo_meta.json` 沒有條目時，網站資料的 `repo_meta` 寫 `{ "missing": true }`。

## starstrata 連動

建置時讀 starstrata 已發布的資料（`<starstrata 網址>/data/search-index.json` 與 `trending.json`）：

- `in_starstrata`：starstrata 有追蹤這個 repo，文章頁附上 starstrata 詳細頁的連結。
- `trending`：今天在 starstrata 的任何一個 Trending 榜上，卡片與文章頁顯示「今日上榜」。這取代標籤裡的 `#trending`。
- 讀不到 starstrata 時兩個欄位都是 `false`，建置照常完成。
- starstrata 那邊：作者短評（`notes.toml`）的 `article` 填 starcore 的文章網址即可連回來，不需要改 starstrata 的程式。

## 網站資料

| 檔案 | 內容 |
|---|---|
| `data/meta.json` | `count`、`ratings`（各推薦程度的篇數）、`archived`（repo 已封存的篇數）、`latest`（最新的 `discovered`）、`repo_meta_at`（文章的 repo 資訊最後抓取時間）、`generated_at`、`locale`、`timezone`、`starstrata_url`（沒有設定時為 `null`） |
| `data/tags.json` | `ratings[]`（`key, label, label_en, desc, desc_en`）、`sources[]`（`key, label, label_en`）、`categories[]`（`key, label, label_en, required, tags[]`；`tags[]` 是 `tag, desc, desc_en, count`） |
| `data/articles.json` | `items[]`，依 `discovered` 新到舊，同一天依 repo 名稱：`repo, title, summary, discovered, homepage, tags, rating（代碼）, source（代碼）, source_url, repo_meta, in_starstrata, trending, text` |
| `data/articles/<owner>/<name>.json` | `{ repo, html, toc }` |

- `text` 是內文的純文字（前 4,000 字），給搜尋用。文章數量是幾十篇，搜尋直接用 `articles.json`，不另外做索引。超過約 300 篇或 2MB 時再拆索引。
- `rating`、`source` 輸出代碼（`must`、`rec`、`ref`、`watch`；`community`、`starstrata`、`other`），文字由 `tags.json` 依介面語言選用。

## 前端

與 starstrata 同一套做法：純 HTML/CSS/JS、hash 路由、`i18n.js` 兩種語言 key 一致、插入 HTML 的資料一律 `esc()`（文章 HTML 已在建置時處理）、主題跟隨系統且可固定、返回還原捲動與焦點。設計規則見 [DESIGN.md](DESIGN.md)，頁面規格與驗收清單見 [pages.md](pages.md)。

| 網址 | 頁面 |
|---|---|
| `#/?tags=a,b&rating=must&sort=stars` | 收藏文章（預設值不寫）。`sort`：`new`（預設）、`rating`、`stars` |
| `#/tags` | 標籤總覽 |
| `#/a/<owner>/<name>` | 文章頁，大小寫不同也找得到 |

- 篩選：推薦程度單選；標籤多選、取交集。標籤面板的數字是「再加上這個標籤後剩幾篇」，0 篇的標籤停用（已選的除外）。
- 網址裡不存在的標籤或推薦程度直接忽略，並把網址改回乾淨的寫法。
- 搜尋排序：標題或 repo 開頭 > 標題或 repo 包含 > 標籤完全相同（可加 `#`）> 摘要包含 > 內文包含（2 個字以上）；同級依推薦程度，再依發現日期。
- 相關文章：與目前文章共用 2 個以上標籤（不計狀態標籤 `stable`、`beta`、`experimental`），最多 3 篇。
- 「近 30 天新增」以瀏覽器的今天為準。
- 文章頁的目錄只捲動到段落、移動焦點，不改變網址。
