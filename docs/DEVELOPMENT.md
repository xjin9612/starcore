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

改了 `web/` 或 `src/starcore/site.py` 時，另外跑瀏覽器測試。第一次執行前先下載 Chromium：

```sh
uv run playwright install chromium
uv run pytest -m e2e
```

預覽網站：先執行 `uv run starcore site`，再執行 `python3 -m http.server -d _site 8000`，開啟 `http://localhost:8000`。用示意文章預覽時加上 `--articles tests/fixtures/articles --repo-meta tests/fixtures/repo_meta.json`（放在 `site` 之前）。

改了 `tags.toml` 時，先更新 skill 再提交：

```sh
uv run python tools/sync_skill.py
```

## 相依套件

- 直接相依寫在 `pyproject.toml`，版本鎖定在 `uv.lock`，兩者都進版控。
- 執行期只有一個外部相依：markdown-it-py，用來把文章轉成 HTML。開發用的工具放在 `dev` 相依群組。
- 修改相依後執行 `uv lock`，再執行 `uv sync`。CI 用 `uv sync --locked`，`uv.lock` 與 `pyproject.toml` 不一致時失敗。

## 測試規則

- 測試不連網路。`tests/conftest.py` 讓 `urllib.request.urlopen` 一律失敗；HTTP 用假的 transport 模擬。
- 測試用的資料放在 `tests/fixtures/`：
  - `articles/`：10 篇示意文章，由 `make_samples.py` 產生。`tests/test_build.py` 檢查兩者一致，改文章時改產生器再重新產生。
  - `repo_meta.json`：示意文章的 repo 資訊。
  - `starstrata/`：starstrata 的 `search-index.json` 與 `trending.json`，格式與 starstrata 網站發布的相同。
  - `graphql/repos.json`：GitHub GraphQL 的真實回應，含查不到的 repo 與大小寫不同的名稱。
- 示意文章只放在 `tests/fixtures/`，不放進 `articles/`。
- 瀏覽器測試放在 `tests/e2e/`，標記為 `e2e`，預設的 `pytest` 不執行。
  - 流程：用 `tests/fixtures/` 的文章、repo 資訊與 starstrata 資料執行 `starcore site`，建出 zh-TW、en 與沒有文章的網站，在本機起 HTTP server，再用 Playwright 開啟。
  - 瀏覽器時鐘固定在 2026-11-25，「近 30 天新增」不隨日子改變。
  - 讀取失敗、載入中、查不到 repo 等狀態，用 Playwright 攔截 `data/*.json` 的請求呈現。
  - 每個測試結束時檢查：沒有 JS 錯誤、沒有失敗的請求、沒有連到本機以外的網址。預期會出錯的測試自己檢查後清空。
  - 用 Playwright 的等待條件，不用固定秒數的等待。
  - `test_prototype_checks.py` 是設計原型的 72 項檢查；`test_acceptance.py` 補上 [pages.md](pages.md) 驗收清單的其他項目。

## 設定

`config.toml` 載入時檢查型別與值，未知的區段或鍵視為錯誤。

| 鍵 | 內容 |
|---|---|
| `site.locale` | 介面語言，`zh-TW` 或 `en`。文章內容固定是繁中 |
| `site.timezone` | 網站顯示時間用的 IANA 時區 |
| `site.url` | 網站網址，用在分享標籤與 Telegram 訊息的文章連結；空字串表示不附 |
| `starstrata.url` | starstrata 已發布網站的網址；空字串表示不讀取 |

網址必須是 `https://` 開頭，讀取時補上結尾的 `/`。

## 命令列

| 指令 | 作用 |
|---|---|
| `starcore site` | 驗證文章並產生靜態網站到 `_site/`；`--starstrata-index`、`--starstrata-trending` 改讀本機的 starstrata 資料 |
| `starcore meta` | 抓取所有文章的 repo 資訊，寫入 `repo_meta.json`。`--only-new` 只查還沒有資料的 repo |
| `starcore notify --before <commit> --after <commit>` | 發送兩個 commit 之間新增文章的 Telegram 通知 |

共用參數：`--config`（預設 `config.toml`）、`--articles`（預設 `articles`）、`--repo-meta`（預設 `repo_meta.json`）、`--tags`（預設 `tags.toml`）。

`meta` 需要環境變數 `GITHUB_TOKEN`。查公開 repo 用 workflow 的 `GITHUB_TOKEN` 即可。token 只從環境變數讀取，錯誤訊息與 log 不輸出 token。

| 結束碼 | 意義 |
|---|---|
| `0` | 成功 |
| `1` | `meta` 有 repo 查詢失敗，其他 repo 的結果照常寫入；或 `notify` 發送失敗 |
| `2` | 設定、`tags.toml`、`repo_meta.json` 或文章有錯誤，或缺少環境變數，沒有產生任何輸出 |

## repo 結構

```
articles/<owner>/<name>.md        文章，一個 repo 一篇
tags.toml                          詞彙清單：推薦程度、來源、標籤（唯一的來源）
skills/starcore-article/SKILL.md   產出文章用的 skill（唯一的來源，修改後重新上傳到 claude.ai）
tools/sync_skill.py                從 tags.toml 更新 skill
config.toml                        網站設定
repo_meta.json                     每日抓取的 repo 資訊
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

- 用 GraphQL 一次查 50 個 repo，以 `repository(owner, name)` 查詢。
- GitHub 回報 `NOT_FOUND`（刪除、轉私人）時寫 `{ "missing": true, "fetched_at": … }`，網站顯示「目前查不到這個 repo 的資訊」。
- repo 改名時 GitHub 會轉址；查到的 `nameWithOwner` 與文章的 `repo` 不同時（大小寫不同也算），記一行警告，提醒作者更新文章路徑。
- `license` 用 SPDX 代碼；沒有授權資訊或 GitHub 判斷不出（`NOASSERTION`）時為 `null`。
- `pushed_at` 是最後 push 的日期，依 `site.timezone` 換算。
- 查詢失敗（連線錯誤、HTTP 錯誤、`NOT_FOUND` 以外的錯誤、格式不對）的 repo 沿用先前的資料，結束碼 `1`。每批獨立處理，一批失敗不影響其他批。5xx 與連線錯誤重試 3 次。
- 只保留目前有文章的 repo；文章刪除後，下次抓取時移除它的資料。
- 文章有錯誤時不抓取，也不改寫 `repo_meta.json`。
- 鍵依字母排序、縮排 1 格，每日的 diff 只顯示變動的欄位。
- 文章在 `repo_meta.json` 沒有條目時，網站資料的 `repo_meta` 寫 `{ "missing": true }`。

## starstrata 連動

建置時讀 starstrata 已發布的資料（`<starstrata.url>data/search-index.json` 與 `data/trending.json`），不改 starstrata 的程式：

- `in_starstrata`：`search-index.json` 有這個 repo（不分大小寫），文章頁附上 starstrata 詳細頁的連結。
- `trending`：在 `trending.json` 的任何一個榜上（任何期間、任何語言），卡片與文章頁顯示「今日上榜」。這取代標籤裡的 `#trending`。
- 只讀兩個欄位：`search-index.json` 每列的第一個值（`full_name`），`trending.json` 每筆的 `full_name`。
- 兩個檔案各自處理。讀不到（連線失敗、HTTP 錯誤、不是 JSON、格式不符）時記警告，對應的欄位全部是 `false`，建置照常完成。5xx 與連線錯誤重試 3 次。
- `starstrata.url` 是空字串時不讀取，兩個欄位都是 `false`。
- `starcore site --starstrata-index <檔案> --starstrata-trending <檔案>` 改讀本機檔案，測試與離線建置用。
- starstrata 那邊：作者短評（`notes.toml`）的 `article` 填 starcore 的文章網址即可連回來，不需要改 starstrata 的程式。

## 網站

`starcore site` 清空輸出目錄，複製 `web/`、`assets/icon.svg` 與 `assets/social-preview.png`，填入 `index.html`，再寫入 `data/`。

- 輸出目錄不是空的、也不是先前產生的網站（有 `index.html` 與 `data/`）時，拒絕清空，結束碼 `2`。
- 所有文章通過驗證後才開始寫檔；有錯誤時不動輸出目錄。
- `repo_meta.json` 不存在時記警告，所有文章顯示查不到 repo 資訊。

`index.html` 用 HTML 註解標出填入位置，未經處理時仍是合法的頁面：

- `<html lang>`：`site.locale` 為 `zh-TW` 時填 `zh-Hant`，`en` 時填 `en`。
- `<!-- site:meta -->`：依 `site.locale` 的說明、Open Graph 與 Twitter card 標籤。`og:url`、`og:image` 用 `site.url` 組成絕對網址；`site.url` 是空字串時不輸出這兩個。
- `<!-- site:repo-link -->` 到 `<!-- /site:repo-link -->`：頁尾的 GitHub 連結，`__REPO_URL__`、`__REPO_NAME__` 換成實際值。repo 依序取 `GITHUB_REPOSITORY` 環境變數與 git 的 `origin` remote；都取不到時移除整段。
- `<!-- site:starstrata-link -->` 到 `<!-- /site:starstrata-link -->`：頁尾的 starstrata 連結，`__STARSTRATA_URL__` 換成 `starstrata.url`；空字串時移除整段。

## 網站資料

| 檔案 | 內容 |
|---|---|
| `data/meta.json` | `count`、`ratings`（各推薦程度的篇數）、`archived`（repo 已封存的篇數）、`latest`（最新的 `discovered`）、`repo_meta_at`（文章的 repo 資訊最後抓取時間）、`generated_at`、`locale`、`timezone`、`starstrata_url`（沒有設定時為 `null`） |
| `data/tags.json` | `ratings[]`（`key, label, label_en, desc, desc_en`）、`sources[]`（`key, label, label_en`）、`categories[]`（`key, label, label_en, required, tags[]`；`tags[]` 是 `tag, desc, desc_en, count`） |
| `data/articles.json` | `items[]`，依 `discovered` 新到舊，同一天依 repo 名稱：`repo, title, summary, discovered, homepage, tags, rating（代碼）, source（代碼）, source_url, repo_meta, in_starstrata, trending, text` |
| `data/articles/<owner>/<name>.json` | `{ repo, html, toc }` |

- `text` 是內文的純文字（前 4,000 字），給搜尋用。文章數量是幾十篇，搜尋直接用 `articles.json`，不另外做索引。超過約 300 篇或 2MB 時再拆索引。
- `rating`、`source` 輸出代碼（`must`、`rec`、`ref`、`watch`；`community`、`starstrata`、`other`），文字由 `tags.json` 依介面語言選用。

## 通知

新文章 push 到 main 並部署後，由「地質學家」bot 發到 Telegram 群組的 starcore 主題：

```
新收藏：NGINX（必備）
高效能的 web server、反向代理與負載平衡器
#cpp #backend #devops #stable #production
https://xjin9612.github.io/starcore/#/a/nginx/nginx
```

- 用 `git diff --find-renames --diff-filter=A <before> <after>` 找出新增的 `articles/<owner>/<name>.md`。修改舊文章、改名或搬移的文章不通知。
- 一篇文章一則訊息。標籤列出文章的全部標籤。`site.locale` 為 `en` 時標題列改為 `New pick: NGINX (Must-have)`，摘要與標籤不變。
- 文章網址是 `<site.url>#/a/<owner>/<name>`，各段 URL 編碼，與 `web/app.js` 的 `articleHref` 一致；改路由時兩邊一起改。`site.url` 是空字串時不附網址。
- `before` 是全為 0 的 SHA（新分支）或找不到的 commit（force push）時記警告並略過，避免把既有文章都當成新文章。
- 建置失敗的 push 不會部署，也不發通知；修正後的 push 裡那篇文章已不是新增，不會補發。
- 重跑 workflow 會重複發送。
- `site.yml` 的 `concurrency` 只保留一個排隊中的執行；排隊中的 push 執行被更新的執行取代時，那次 push 新增的文章不會通知。
- 用 Bot API `sendMessage`，`parse_mode` 為 `HTML`，關閉連結預覽；標題與摘要做 HTML 跳脫。
- 單則訊息超過 4096 字元時依行分段發送。每則最多嘗試 3 次：連線錯誤與 5xx 間隔 1、2 秒重試；429 且 `retry_after` 不超過 60 秒時等待後重試。
- `sendMessage` 不是冪等操作：Telegram 已收下但回應失敗時，重試會重複發送。
- bot token 在請求網址裡，例外訊息與 log 不帶網址。
- bot token、群組 id 放在 repo secrets：`TELEGRAM_BOT_TOKEN`、`TELEGRAM_CHAT_ID`。未設定時略過發送，結束碼 `0`。
- 主題 id 放在 repository variable `TELEGRAM_THREAD_ID`。它不是祕密，可以寫進 log。規則與 starstrata 相同：
  - 沒有設定或只有空白：不帶 `message_thread_id`。群組開啟 Topics 時發到 General。
  - 去掉前後空白後只有 ASCII 數字、且大於 0：每則訊息與每個分段都帶 `message_thread_id`。
  - 其他值：結束碼 `2`，不發送。不退回 General，避免訊息發錯主題卻沒人發現。
- 三個專案共用同一個 bot 與群組，各自一個主題。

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
- 搜尋索引讀取失敗時，下拉選單顯示原因與「重試」按鈕。

## GitHub Actions

| workflow | 觸發 | 內容 |
|---|---|---|
| `ci.yml` | push 到 `main`、pull request | `sync_skill.py --check`、ruff、mypy、pytest、建置網站；另一個 job 跑瀏覽器測試 |
| `site.yml` | push 到 `main`、每日排程、`workflow_dispatch` | 抓取 repo 資訊並 commit，建置網站並部署到 GitHub Pages |

- 第三方 action 一律固定到 commit SHA。
- runner 固定為 `ubuntu-26.04`，不用 `ubuntu-latest`。uv 版本固定在 workflow 的 `UV_VERSION`。
- 相依套件用 `uv sync --locked` 安裝，`uv.lock` 過期時失敗。部署只安裝執行期相依（`--no-dev`）。
- `site.yml` 只在 `main` 執行，設定 `concurrency`，同時只允許一個執行，後到的排隊等待。
- `site.yml` 的 `meta` job：
  - 排程與手動執行時查全部文章；push 時加 `--only-new`，只查新文章，新文章部署時就有 repo 資訊。
  - `repo_meta.json` 有變動才 commit，以 `github-actions[bot]` push 到 `main`；push 失敗時 rebase 後重試，最多 3 次。
  - 抓取部分失敗時照常 commit 已取得的資料，job 最後標為失敗。
  - `GITHUB_TOKEN` 權限為 `contents: write`。`GITHUB_TOKEN` push 的 commit 不會再觸發 workflow。
- `build` job 在 `meta` 之後執行，checkout 分支最新的 commit；`meta` 失敗時仍用現有資料照常部署。
- `notify` job 只在 push 時執行，在 `deploy` 成功後發送新文章通知。checkout 完整歷史，比較 `github.event.before` 與 `github.sha`。
- 每日排程在 UTC 23:41，晚於 starstrata 的每日更新，「今日上榜」才會對上 starstrata 當天的榜單。
- Dependabot 每週檢查 uv 套件與 GitHub Actions 的更新（`.github/dependabot.yml`）。
- GitHub Pages 的來源要設成 GitHub Actions。
