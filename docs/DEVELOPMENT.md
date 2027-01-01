# 開發說明

本文件說明開發環境、文章格式、網站資料與建置流程。使用方式見 [README](../README.md)。

## 運作流程

`Site` workflow 由 push 到 `main`、每日排程或手動執行觸發：

```mermaid
flowchart LR
  trigger["push／每日排程／手動"] --> check["check：sync_skill、ruff、mypy、pytest"]
  check --> meta["meta：starcore meta"]
  graphql[("GitHub GraphQL")] --> meta
  meta -->|"commit repo_meta.json"| main[("main")]
  check --> build["build：starcore site"]
  meta --> build
  main --> build
  strata[("starstrata 已發布的資料")] --> build
  build --> deploy["deploy"] --> pages[("GitHub Pages")]
  check -->|檢查通過的 commit| notify
  deploy -->|"只在 push 時"| notify["notify：starcore notify"] --> telegram[("Telegram")]
```

- `check` 失敗時其餘 job 都不執行。
- `meta` 失敗時 `build` 照常執行，用 `main` 上現有的 `repo_meta.json`。
- `notify` 只在 push 觸發、且 `deploy` 成功時執行。

## 開發環境

需要 Python 3.14 以上與 [uv](https://docs.astral.sh/uv/)，以及 Node.js 26（版本寫在 `.node-version`）。`tests/test_i18n.py` 與 `tests/test_web.py` 用 `node` 執行 `web/` 的程式，不需要 npm 套件。

```sh
uv sync --locked
```

提交前四項檢查都要通過。CI 另外檢查 skill 與 `tags.toml` 一致，並建置 `articles/` 的真實文章：

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

改了 `web/`，或 `src/starcore/` 的 `site.py`、`site_page.py`、`build.py`、`render.py` 時，另外跑瀏覽器測試。第一次執行前先下載 Chromium：

```sh
uv run playwright install chromium
uv run pytest -m e2e
```

預覽網站：先執行 `uv run starcore site`，再執行 `uv run python tools/serve.py`，開啟 `http://localhost:8000`。`web/` 的 css、js 直接讀原始檔，存檔後重新整理就生效；改了 `web/index.html`、文章或 Python 端要重跑 `starcore site`。用示意文章預覽時加上 `--articles tests/fixtures/articles --repo-meta tests/fixtures/repo_meta.json`（放在 `site` 之前）。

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
- 測試不依賴 repo 的 `config.toml` 與 `tags.toml` 的內容，也不依賴使用者的 git 設定：設定檔由 `tests/support.py` 產生，詞彙用 `tests/fixtures/tags.toml`，呼叫 git 的測試設定 `GIT_CONFIG_GLOBAL=/dev/null`。
  - 例外是 `tests/test_cli.py` 的 `test_repo_files_build`：用 repo 的 `config.toml`、`tags.toml`、`articles/`、`repo_meta.json` 建置網站，確認真實文章通過驗證。
  - `tests/test_config.py`、`tests/test_vocab.py` 只檢查 repo 的兩個檔案讀得進來，`tests/test_sync_skill.py` 檢查 skill 與 `tags.toml` 一致。
- `tests/conftest.py` 在每個測試前移除環境變數 `GITHUB_TOKEN` 與 `TELEGRAM_*`，需要的測試自己設定。
- 測試用的資料放在 `tests/fixtures/`：
  - `articles/`：10 篇示意文章，由 `make_samples.py` 產生。`tests/test_build.py` 檢查兩者一致，改文章時改產生器再重新產生。
  - `repo_meta.json`：示意文章的 repo 資訊。
  - `starstrata/`：starstrata 的 `search-index.json`、`trending.json` 與 `meta.json`，格式與 starstrata 網站發布的相同。
  - `graphql/repos.json`：GitHub GraphQL 的真實回應，含查不到的 repo 與大小寫不同的名稱。
- 示意文章只放在 `tests/fixtures/`，不放進 `articles/`。
- 瀏覽器測試放在 `tests/e2e/`，標記為 `e2e`，預設的 `pytest` 不執行。
  - 流程：用 `tests/fixtures/` 的文章、repo 資訊與 starstrata 資料執行 `starcore site`，建出 zh-TW、en 與沒有文章的網站，在本機起 HTTP server，再用 Playwright 開啟。
  - 瀏覽器時鐘固定在 2026-11-25、時區固定為 `Asia/Taipei`，「近 30 天新增」不隨執行的日子與環境改變。
  - 讀取失敗、載入中、查不到 repo 等狀態，用 Playwright 攔截 `data/*.json` 的請求呈現。
  - 每個測試結束時檢查：沒有 JS 錯誤、沒有失敗的請求（含連線失敗）、沒有連到本機以外的網址。預期會出錯的測試自己檢查後清空。
  - 用 Playwright 的等待條件，不用固定秒數的等待。
  - `test_pages.py`：收藏文章頁、文章頁、標籤頁、搜尋、主題、載入狀態、英文介面與寬度的檢查。`test_acceptance.py`：[pages.md](pages.md) 驗收清單中 `test_pages.py` 沒有涵蓋的項目。`test_themes.py`：各頁面與狀態在 zh／en × 淺色／深色下的文字對比（一般文字至少 4.5:1、大字至少 3:1，停用的控制項除外）與橫向捲軸。

## 設定

`config.toml` 載入時檢查型別與值，未知的區段或鍵視為錯誤。

| 鍵 | 內容 |
|---|---|
| `site.locale` | 介面語言，`zh-TW` 或 `en`。文章內容固定是繁中 |
| `site.timezone` | 網站顯示時間用的 IANA 時區；`repo_meta.json` 的 `pushed_at` 日期也依此換算 |
| `site.url` | 網站網址，用在分享標籤與 Telegram 訊息的文章連結；空字串表示不附 |
| `starstrata.url` | starstrata 已發布網站的網址，也用在頁尾的家族連結；空字串表示不讀取、不列出 |
| `starfault.url` | starfault 網站的網址，只用在頁尾的家族連結；空字串表示不列出 |

網址必須是 `https://` 開頭、有主機名稱，不可含空白、引號、`<`、`>`、`\`、`?`、`#`；讀取時補上結尾的 `/`。

## 命令列

| 指令 | 作用 |
|---|---|
| `starcore site` | 驗證文章並產生靜態網站 |
| `starcore meta` | 抓取所有文章的 repo 資訊，寫入 `repo_meta.json` |
| `starcore notify --before <commit> --after <commit>` | 發送兩個 commit 之間新增文章的 Telegram 通知 |

共用參數放在指令名稱之前：`--config`（預設 `config.toml`）、`--articles`（預設 `articles`）、`--repo-meta`（預設 `repo_meta.json`）、`--tags`（預設 `tags.toml`）。

| 指令 | 參數 |
|---|---|
| `site` | `--out`（預設 `_site`）、`--web`（預設 `web`）、`--assets`（預設 `assets`）；`--starstrata-index`、`--starstrata-trending` 改讀本機的 starstrata 資料 |
| `meta` | `--only-new`：只查 `repo_meta.json` 還沒有的 repo |
| `notify` | `--git-dir`（預設 `.`）：git repo 的目錄 |

`meta` 需要環境變數 `GITHUB_TOKEN`。查公開 repo 用 workflow 的 `GITHUB_TOKEN` 即可。token 只從環境變數讀取，錯誤訊息與 log 不輸出 token。

| 結束碼 | 意義 |
|---|---|
| `0` | 成功 |
| `1` | `meta` 有 repo 查詢失敗，其他 repo 的結果照常寫入；或 `notify` 有訊息發送失敗，其他訊息照常發送 |
| `2` | 輸入有錯誤或寫檔失敗，沒有產生任何輸出：設定、`tags.toml`、`repo_meta.json`、文章、`meta` 缺 `GITHUB_TOKEN`、`TELEGRAM_THREAD_ID` 不合法、輸出目錄不能取代、`site` 或 `meta` 寫檔失敗、`notify` 的 git repo 或 `--after` 找不到 |

## repo 結構

```
articles/<owner>/<name>.md        文章，一個 repo 一篇
tags.toml                          詞彙清單：推薦程度、來源、標籤（唯一的來源）
skills/starcore-article/SKILL.md   產出文章用的 skill（唯一的來源）
tools/sync_skill.py                從 tags.toml 更新 skill
tools/serve.py                     本機預覽網站，web/ 的改動存檔即生效
config.toml                        網站設定
repo_meta.json                     每日抓取的 repo 資訊
src/starcore/                      建置程式
web/                               前端
web/shared/                        共用外殼（base.css、shell.js），三站相同，不在本站修改
assets/                            icon.svg、icon.png、social-preview.svg、social-preview.png
tests/                             pytest；tests/e2e/ 是瀏覽器測試
```

## 單一來源

| 內容 | 唯一的來源 | 由它產生或驗證 |
|---|---|---|
| 推薦程度、來源、標籤 | `tags.toml` | skill 的三段（`tools/sync_skill.py`）、文章驗證、`data/tags.json` |
| 文章格式 | `skills/starcore-article/SKILL.md` | 建置時的欄位驗證規則與它一致 |
| 文章內容 | `articles/` | `data/articles.json`、`data/search.json`、`data/articles/<owner>/<name>.json` |

- skill 裡 `<!-- sync:start X -->` 到 `<!-- sync:end X -->` 之間的內容由 `tools/sync_skill.py` 產生，不手改。CI 執行 `sync_skill.py --check`，不一致時失敗。
- Claude Code 不會自動載入 `skills/`，由 `AGENTS.md` 指定寫文章時讀取 SKILL.md。
- `tags.toml` 格式不對時建置失敗：缺欄位、未知的鍵、key 或 label 重複、同一個標籤出現在兩個分類、沒有 `required` 分類。
- key 與標籤只能用小寫英數與 `-`（例如 `self-hosted`）：它們會出現在網址參數與文章的逗號清單裡。

## 文章格式

檔案開頭的欄位（skill 的寫法）：

| 欄位 | 必填 | 規則 |
|---|---|---|
| `title` | 是 | 項目名稱，100 字元以內 |
| `summary` | 是 | 一句話，60 字元以內，顯示在收藏文章頁的卡片與列表 |
| `discovered` | 是 | `YYYY-MM-DD` |
| `repo` | 是 | `owner/name`，必須與檔案路徑 `articles/<owner>/<name>.md` 完全相同 |
| `tags` | 是 | `[a, b, c]`，3 到 5 個，只能用 `tags.toml` 的標籤，至少一個來自 `required` 分類（程式語言 & 框架），不可重複 |
| `rating` | 是 | `tags.toml` 的 `ratings[].label` 之一（必備／推薦／參考／觀望） |
| `source` | 是 | `tags.toml` 的 `sources[].label` 之一（社群／starstrata／其他） |
| `homepage` | 否 | 以 `https://` 開頭的完整網址 |
| `source_url` | 否 | 以 `https://` 開頭的完整網址 |

- HTTP 與 HTTPS 網址須有主機名稱，不能含空白。指定連接埠時須填入 0 到 65535 的整數。建置只檢查格式，不連線確認網址是否可用。
- 內文可用完整網址、`//host` 與 `#段落`。網站不提供文章目錄下的檔案，因此不接受 `docs/a.md` 等相對路徑。
- 欄位區只支援 `key: value`、`key: [a, b]` 與行尾 ` # 註解`（空白加 `#`；網址裡的 `/#/` 不算註解）。不引入 YAML 套件。
- `title` 與 `summary` 不能含「空白 + `#`」：它會被當成註解截掉，所以直接報錯。`C#` 這類沒有前置空白的寫法可以。
- `tags` 以外的欄位不能寫成清單。
- 值不加引號：前後是成對的 `"` 或 `'` 時報錯。
- 檔案路徑的 owner 與 name 只能用英數、`_`、`.`、`-`。`articles/` 底下除了 `.gitkeep`，其他檔案（其他層級、副檔名不是小寫 `.md`）都視為錯誤。
- 檔案用 UTF-8；開頭的 BOM 會被略過。
- 不認得的欄位、缺欄位、值不合規則、內文的連結網址無法解析：建置失敗（結束碼 2），列出每篇的每個錯誤。同一個 repo（不分大小寫）有兩篇也失敗。
- 標籤不在清單裡時，訊息寫明「先加進 tags.toml」。不做「只警告」的模式，避免篩選出現沒有分類的標籤。
- 內文第一個 `#` 標題不輸出，文章標題由頁面的 `h1` 顯示。
- 其他標題維持自身層級（`##` 輸出 `h2`）；之後再出現的 `#` 輸出 `h2`。
- 內文不支援圖片，有圖片時建置失敗：圖片會讓讀者的瀏覽器連到第三方主機。

## 內文轉 HTML

- 用 markdown-it-py，preset `commonmark` 加上 `table`；`html` 關閉，文章裡的 HTML 標籤只會顯示成文字。前端不經跳脫就插入轉出的 HTML，`html` 必須保持關閉。
- 外部連結（scheme 是 `http` 或 `https`，不分大小寫；或 `//host` 開頭）加 `target="_blank" rel="noopener noreferrer"`。
- 每個 `##` 段落產生 `id` 與目錄項目 `{ id, text }`：
  - `text` 是標題的純文字，不含 `**`、反引號等標記。
  - `id` 去掉開頭的 emoji 與符號，轉成小寫；去掉後是空字串時用 `section`。
  - 與前面的段落重複，或與頁面外框的 id（`render.py` 的 `RESERVED_IDS`，例如 `main`、`live`）相同時，加 `-2`、`-3`。測試檢查 `RESERVED_IDS` 涵蓋 `web/` 裡全小寫的 id。
- 表格包一層 `<div class="md-table-wrap">`，窄螢幕可以水平捲動。

## repo 資訊

GitHub Actions 每天抓一次每篇文章的 repo 資訊，存成 `repo_meta.json`（commit 進 repo，與 starstrata 的資料一樣可追溯）：

```json
{ "owner/name": { "stars": 33216, "language": "C", "license": "BSD-2-Clause", "pushed_at": "2026-11-24", "archived": false, "fetched_at": "2026-11-25T00:10:00+00:00" } }
```

- 用 GraphQL 一次查 50 個 repo，以 `repository(owner, name)` 查詢。
- GitHub 對整個 repo 回報 `NOT_FOUND`（刪除、轉私人）時寫 `{ "missing": true, "fetched_at": … }`，網站顯示「目前查不到這個 repo 的資訊」。
- repo 改名時 GitHub 會轉址；查到的 `nameWithOwner` 與文章的 `repo` 不同時（大小寫不同也算），記一行警告，提醒作者更新文章路徑。
- `license` 用 SPDX 代碼；沒有授權資訊或 GitHub 判斷不出（`NOASSERTION`）時為 `null`。
- `pushed_at` 是最後 push 的日期，依 `site.timezone` 換算。
- 子欄位回報錯誤、缺少查詢欄位或格式錯誤都算查詢失敗。允許空值的欄位仍可回傳 `null`。
- 查詢失敗的 repo 沿用先前的資料，結束碼 `1`。每批獨立處理，一批失敗不影響其他批。5xx 與連線錯誤最多嘗試 3 次。
- 只保留目前有文章的 repo；文章刪除後，下次抓取時移除它的資料。
- 文章有錯誤時不抓取，也不改寫 `repo_meta.json`。
- 鍵依字母排序、縮排 1 格，每日的 diff 只顯示變動的欄位。
- 文章在 `repo_meta.json` 沒有條目時，網站資料的 `repo_meta` 寫 `{ "missing": true }`。
- 讀取時檢查每個條目：鍵是 `owner/name`；欄位正好是上面六個（或 `missing` 與 `fetched_at`）；`stars` 是非負整數、`archived` 是布林、`pushed_at` 是日期或 `null`、`fetched_at` 是含時區的 ISO 8601 時間。不符合時 `site` 與 `meta` 以結束碼 `2` 停止。
- `data/meta.json` 的 `repo_meta_at` 取全站最晚的 `fetched_at`。文章頁顯示該 repo 的 `fetched_at`。舊資料缺少此欄位時才用全站時間。

## starstrata 連動

建置時讀 starstrata 已發布的資料（`<starstrata.url>` 底下的 `data/search-index.json`、`data/trending.json` 與 `data/meta.json`），不改 starstrata 的程式：

- `starstrata_repo`：`search-index.json` 裡這個 repo 的名稱（比對不分大小寫），沒有時是 `null`。文章頁用它連到 starstrata 的詳細頁：詳細頁的網址區分大小寫，文章的拼法不一定相同。
- `trending`：在 `trending.json` 的任何一個榜上（任何期間、任何語言），卡片與文章頁顯示「Trending」，提示文字列出資料日期與各榜的期間、語言。`tags.toml` 不設 `trending` 標籤。
- 只讀三個欄位：`search-index.json` 每列的第一個值（`full_name`），`trending.json` 每筆的 `full_name`，`meta.json` 的 `data_date`。
- 三個檔案各自處理。讀不到（連線失敗、HTTP 錯誤、不是 JSON、格式不符）時記警告，`starstrata_repo` 與資料日期是 `null`，`trending` 是 `false`，建置照常完成。5xx 與連線錯誤最多嘗試 3 次。
- `starstrata.url` 是空字串時不讀取，欄位的值與讀不到時相同。
- `starcore site --starstrata-index <檔案> --starstrata-trending <檔案>` 改讀本機檔案，測試與離線建置用。指定 `--starstrata-trending` 時不讀 `meta.json`，資料日期是 `null`。
- starstrata 建置時讀本站的 `data/articles.json`（`repo`、`rating`）與 `data/tags.json`（`ratings` 的 `key`、`label`、`label_en`），在 repo 詳細頁附上推薦程度與文章連結。這幾個欄位是給 starstrata 的公開介面，改名或改格式時要同步改 starstrata 的 `src/starstrata/starcore.py`。
- 文章網址的格式 `#/a/<owner>/<name>` 也在這個介面裡，改路由時一樣要同步。
- starstrata 的 `notes.toml` 的 `article` 只用於 starcore 以外的文章。

## 網站

`starcore site` 在輸出目錄旁的暫存目錄建好網站，再整個換掉輸出目錄：複製 `web/`（含子目錄）、`assets/icon.svg` 與 `assets/social-preview.png`，填入 `index.html`，寫入 `data/`，最後放一個空的標記檔 `.starcore-site`。

- 只取代空目錄或有 `.starcore-site` 的目錄；其他情況（有其他檔案、是檔案、是 symlink）拒絕，結束碼 `2`。
- 輸出目錄與 `web/`、`assets/`、文章目錄重疊（相同或互相包含）時拒絕，結束碼 `2`。
- 所有文章通過驗證後才開始寫檔。驗證失敗或寫檔失敗時，輸出目錄維持原樣，暫存目錄刪除。
- 舊網站先改名成備份目錄，新網站換上後才刪除；刪不掉時留下 `.<輸出目錄名稱>-*-old`。
- `.starcore-site` 會跟著網站部署，內容是空的。
- `repo_meta.json` 不存在時記警告，所有文章顯示查不到 repo 資訊。

`index.html` 用 HTML 註解標出填入位置，未經處理時仍是合法的頁面：

- `<html lang>`：`site.locale` 為 `zh-TW` 時填 `zh-Hant`，`en` 時填 `en`。
- `<!-- site:meta -->`：依 `site.locale` 的說明、Open Graph 與 Twitter card 標籤。`og:url`、`og:image` 用 `site.url` 組成絕對網址；`site.url` 是空字串時不輸出這兩個。
- `<!-- site:repo-link -->` 到 `<!-- /site:repo-link -->`：頁尾的 GitHub 連結，`__REPO_URL__`、`__REPO_NAME__` 換成實際值。repo 依序取 `GITHUB_REPOSITORY` 環境變數與 git 的 `origin` remote（主機必須是 github.com）；都取不到時移除整段。
- `<!-- site:starstrata-link -->` 到 `<!-- /site:starstrata-link -->`、`<!-- site:starfault-link -->` 到 `<!-- /site:starfault-link -->`：頁尾家族導覽裡的 starstrata、starfault 連結，`__STARSTRATA_URL__`、`__STARFAULT_URL__` 換成 `starstrata.url`、`starfault.url`；空字串時移除整段。
- `index.html` 引用的本地 `.css`、`.js`（含 `shared/` 等子目錄，不含 `..`）網址加上 `?v=` 與檔案內容 SHA-256 的前 10 碼。檔案一改網址就變，瀏覽器不會沿用 GitHub Pages 快取的舊檔。
- 頁尾是三站共通的家族導覽：左邊是「地層觀測站」與三站的按鈕，右邊是 GitHub 原始碼按鈕。按鈕有外框並附各站 icon；starcore 是目前這站，用主色框標出，不做連結。
- `web/family/` 的 icon 是複本，來源換 icon 時要重新複製：`starstrata.svg`、`starfault.svg` 來自各 repo 的 `assets/icon.svg`；`observatory.svg` 是地層觀測站的群組頭像。

## 網站資料

| 檔案 | 內容 |
|---|---|
| `data/meta.json` | `count`、`ratings`（各推薦程度的篇數）、`archived`（repo 已封存的篇數）、`latest`（最新的 `discovered`）、`repo_meta_at`（文章的 repo 資訊最後抓取時間）、`generated_at`、`locale`、`timezone`、`starstrata_url`（沒有設定時為 `null`）、`trending_date`（starstrata 榜單的資料日期，讀不到時為 `null`） |
| `data/tags.json` | `ratings[]`（`key, label, label_en, desc, desc_en`）、`sources[]`（`key, label, label_en`）、`categories[]`（`key, label, label_en, required, tags[]`；`tags[]` 是 `tag, desc, desc_en, count`） |
| `data/articles.json` | `items[]`，依 `discovered` 新到舊，同一天依 repo 名稱：`repo, title, summary, discovered, homepage, tags, rating（代碼）, source（代碼）, source_url, repo_meta, starstrata_repo, trending, trending_boards`。`trending_boards` 是上榜的 `[期間, 語言]` 陣列，用 starstrata 的代號，總榜的語言是 `all` |
| `data/search.json` | `items[]`，順序同 `articles.json`：`repo, text` |
| `data/articles/<owner>/<name>.json` | `{ repo, html, toc }` |

- `text` 是內文全文的純文字。區塊之間以空白分隔，粗體、連結等行內標記不插入空白。
- 收藏文章頁讀取 `meta.json`、`articles.json` 和 `tags.json`。搜尋框第一次取得焦點時才讀 `search.json`。
- 快取到期後，搜尋仍沿用已載入的索引。頁面成功重讀文章或詞彙後，搜尋會重新讀取全文。分頁跨 UTC 日期回到前景時，共用快取與搜尋索引一併失效。
- `rating`、`source` 輸出代碼（`must`、`rec`、`ref`、`watch`；`community`、`starstrata`、`other`），文字由 `tags.json` 依介面語言選用。

## 通知

新文章 push 到 main 並部署後，發一則 Telegram 訊息：

```
新收藏：NGINX（必備）
高效能的 web server、反向代理與負載平衡器
#cpp #backend #devops #production
https://xjin9612.github.io/starcore/#/a/nginx/nginx
```

- 用 `git diff --name-status --find-renames <before> <after>` 找出狀態為新增（`A`）的 `articles/<owner>/<name>.md`。以下情況不通知：
  - 修改既有文章。
  - git 判斷為改名或搬移（內容相似度 50% 以上）。
  - `before` 已有同一個 repo（不分大小寫）的文章，例如只改大小寫的搬移。
- 搬移時同時大幅改寫（相似度低於 50%）、刪除後在之後的 push 加回，都會再通知一次。
- 一篇文章一則訊息。標籤列出文章的全部標籤；Telegram 的 hashtag 遇到 `-` 就結束，所以 `-` 換成 `_`（`self-hosted` 寫成 `#self_hosted`）。`site.locale` 為 `en` 時標題列改為 `New pick: NGINX (Must-have)`，摘要與標籤不變。
- 文章網址是 `<site.url>#/a/<owner>/<name>`，各段 URL 編碼，與 `web/app.js` 的 `articleHref` 一致；改路由時兩邊一起改。`site.url` 是空字串時不附網址。
- `before` 是全為 0 的 SHA（新分支）或找不到的 commit（force push）時記警告並略過，避免把既有文章都當成新文章。
- `--git-dir` 不是 git repo、`after` 找不到時，結束碼 `2`。
- 建置失敗的 push 不會部署，也不發通知；修正後的 push 裡那篇文章已不是新增，不會補發。
- 原始 push 決定新增範圍。通知使用建置版本的文章、詞彙與設定。若文章已撤回或搬離原路徑，記錄警告並略過。
- 重跑 workflow 會重複發送。
- 用「Re-run failed jobs」重跑舊的執行時，如果 `main` 除了 `repo_meta.json` 還有較新的內容，`meta` 與 `build` 失敗，不會部署回舊的內容；這時改用「Re-run all jobs」。
- 只有 `deploy` 失敗時，「Re-run failed jobs」不會重新建置網站，所以 `deploy` 直接失敗；改用「Re-run all jobs」。
- 上傳的網站檔案名稱帶有第幾次執行，例如 `github-pages-2`，`deploy` 依名稱取用。同一次執行裡有兩個同名的檔案時，[deploy-pages 會失敗](https://github.com/actions/deploy-pages/blob/368f82528645a54fb793d4d04e342629a3f51346/src/internal/api-client.js)；「Re-run failed jobs」重跑上傳的 job 時就會多一個。
- `site.yml` 的 `concurrency` 依序排隊，上限 100 個；超過上限時 GitHub 取消新的執行，那次 push 新增的文章不會通知。
- 用 Bot API `sendMessage`，`parse_mode` 為 `HTML`，關閉連結預覽；標題、摘要、標籤與網址做 HTML 跳脫。
- 某則訊息發送失敗時，其他文章照常發送，最後結束碼 `1`，log 列出失敗的 repo。失敗的文章不會自動補發。
- 訊息之間間隔 3 秒（`MESSAGE_INTERVAL_SECONDS`），每個分段與發送失敗的訊息都算一則，第一則之前不等待。Telegram 對同一群組約每分鐘 20 則（[Bot FAQ](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this)）。
- `notify` job 的時限是 10 分鐘；間隔 3 秒時，一次 push 發得完的訊息少於 200 則。
- 單則訊息超過 4096 字元時依行分段發送。每則最多嘗試 3 次：連線錯誤與 5xx 間隔 1、2 秒重試；429 且 `retry_after` 是 0 到 60 的整數時等待後重試。
- `title` 最多 100 字元、`summary` 最多 60 字元，通知訊息不會超過 4096 字元。分段時的硬切不避開 HTML 標籤與 entity。
- `sendMessage` 不是冪等操作：Telegram 已收下但回應失敗時，重試會重複發送。
- bot token 在請求網址裡，例外訊息與 log 不帶網址。
- bot token、群組 id 放在 repo secrets：`TELEGRAM_BOT_TOKEN`、`TELEGRAM_CHAT_ID`。未設定時略過發送，結束碼 `0`。
- 主題 id 放在 repository variable `TELEGRAM_THREAD_ID`。它不是祕密，可以寫進 log。規則與 starstrata 相同：
  - 沒有設定或只有空白：不帶 `message_thread_id`。群組開啟 Topics 時發到 General。
  - 去掉前後空白後只有 ASCII 數字、且大於 0：每則訊息與每個分段都帶 `message_thread_id`。
  - 其他值：結束碼 `2`，不發送；沒有設定 token 時也一樣。不退回 General，避免訊息發錯主題卻沒人發現。

## 前端

與 starstrata 同一套做法：純 HTML/CSS/JS、hash 路由、`i18n.js` 兩種語言 key 一致、插入 HTML 的資料一律 `esc()`（文章 HTML 已在建置時處理）、主題跟隨系統且可固定、返回還原捲動與焦點。設計規則見 [DESIGN.md](DESIGN.md)，頁面規格與驗收清單見 [pages.md](pages.md)。

| 網址 | 頁面 |
|---|---|
| `#/?tags=a,b&rating=must&recent=30&archived=1&sort=stars` | 收藏文章頁（預設值不寫）。`recent=30` 只列近 30 天新增，`archived=1` 只列 repo 已封存。`sort`：`new`（預設）、`rating`、`stars` |
| `#/tags` | 標籤總覽 |
| `#/a/<owner>/<name>` | 文章頁，大小寫不同也找得到 |

結尾的 `/` 忽略；不認得的路徑與沒有 repo 的 `#/a/` 改成 `#/`。

- 篩選：推薦程度單選；標籤多選、取交集。標籤面板的數字是「再加上這個標籤後剩幾篇」，0 篇的標籤停用（已選的除外）。
- 網址裡不存在的標籤、推薦程度，以及 `recent`、`archived` 的其他值直接忽略，並把網址改回乾淨的寫法。
- 長清單依三站共通的原則分批顯示：每批卡片檢視 24 篇、列表檢視 48 篇；清單下方有「顯示更多（還有 N 篇）」按鈕，捲到接近按鈕時自動再接一批，自動載入到 4 批為止，之後只用按鈕，頁尾才捲得到。只附加新項目、不重繪已顯示的項目；載入後由 `aria-live` 念出已顯示篇數，按按鈕時焦點移到第一個新項目。超過一批才有這一區。改篩選、排序或檢視時從第一批重新開始，返回時還原已載入的篇數；自動載入的上限依目前的檢視計算；沒有 `IntersectionObserver` 時只用按鈕。
- 數字列的數字是連結：收藏文章 → `#/`、推薦程度最高一級（必備）→ `?rating=must`、近 30 天新增 → `?recent=30`、已封存 → `?archived=1`；0 篇時不是連結。
- 搜尋以空白分詞，每個詞都要符合；一篇的名次取各詞中最低的一級。
- 搜尋排序：標題或 repo 開頭 > 標題或 repo 包含 > 標籤完全相同（可加 `#`）> 摘要包含 > 內文包含（2 個字以上，或單一中文字）；同級依推薦程度，再依發現日期。
- 相關文章：與目前文章共用 2 個以上標籤（不計狀態標籤 `beta`、`experimental`），最多 3 篇。
- 「近 30 天新增」是瀏覽器本地日期的今天與前 29 天，不含未來日期。午夜或分頁回到前景時，依畫面已載入的資料更新篇數與篩選結果。
- 「跳到主要內容」、文章頁的目錄與內文的 `#段落` 連結只捲動、移動焦點，不改變網址。
- `articles.json` 或 `tags.json` 讀取失敗時，搜尋下拉選單顯示原因與「重試」按鈕。只有 `search.json` 讀不到（含格式不對）時，照常搜尋標題、repo、標籤與摘要，下拉選單底部註明內文搜尋暫時無法使用，並附「重試」。

## GitHub Actions

| workflow | 觸發 | 內容 |
|---|---|---|
| `ci.yml` | push 到 `main`、pull request | `sync_skill.py --check`、ruff、mypy、pytest、建置網站；另一個 job 跑瀏覽器測試 |
| `site.yml` | push 到 `main`、每日排程、`workflow_dispatch` | 檢查程式，抓取 repo 資訊並 commit，建置網站並部署到 GitHub Pages，push 時發送新文章通知 |

- 第三方 action 一律固定到 commit SHA。
- runner 固定為 `ubuntu-26.04`，不用 `ubuntu-latest`。
- uv 版本固定在兩個 workflow 的 `UV_VERSION`，setup-uv 設定 `require-checksums: true`。`UV_VERSION` 必須在 setup-uv 內建的 checksum 清單裡，否則 job 失敗。Dependabot 升級 setup-uv 時不會改 `UV_VERSION`，要手動改兩個 workflow；`pyproject.toml` 的 `uv_build` 範圍也要涵蓋同一個 minor 版本。
- 相依套件用 `uv sync --locked` 安裝，`uv.lock` 過期時失敗。部署只安裝執行期相依（`--no-dev`）。
- `site.yml` 只在 `main` 執行。`concurrency` 同時只允許一個執行，其餘依序排隊（`queue: max`，上限 100 個）。
- `site.yml` 的 `check` job 跑 `sync_skill.py --check`、ruff、mypy、pytest，失敗時不抓取 repo 資訊也不部署。瀏覽器測試只在 `ci.yml` 跑。
- `check` 取 checkout 當下 `main` 最新的 commit。`meta`、`build` 與 `notify` 使用通過檢查的 commit。之後的 push 由排隊的下一次執行處理。
- `site.yml` 的 `meta` job：
  - 排程與手動執行時查全部文章；push 時加 `--only-new`，只查新文章，新文章部署時就有 repo 資訊。
  - `repo_meta.json` 有變動才 commit，以 `github-actions[bot]` push 到 `main`；push 失敗時 rebase 後重試，最多 3 次。rebase 帶 `--autostash`，未 commit 的變動不擋住 push。commit 訊息的日期依 `site.timezone`。
  - 抓取部分失敗時照常 commit 已取得的資料，job 最後標為失敗。
  - `GITHUB_TOKEN` 權限為 `contents: write`。`GITHUB_TOKEN` push 的 commit 不會再觸發 workflow。
- `build` 在 `check` 與 `meta` 之後執行。只有 `repo_meta.json` 另外取自最新的 `main`。`meta` 失敗時仍用現有資料照常部署。
- `notify` job 只在 push 時執行，在 `deploy` 成功後發送新文章通知。checkout 完整歷史，比較 `github.event.before` 與 `github.sha`。
- 每日排程在 UTC 23:41，晚於 starstrata 的每日更新，「Trending」標示才會對上 starstrata 當天的榜單。
- GitHub 負載高時會延後或丟棄排程的執行（[官方文件](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)）。要準時更新時，由外部 cron 呼叫 [`workflow_dispatch`](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event)，排在 starstrata 部署完成之後，GitHub 的排程留作備援。
  - 延遲的排程之後仍會再執行：重新抓取 repo 資訊並部署，不發通知。starstrata 晚完成時，這次執行會補正「Trending」。
  - 沒有外部 cron 時，只靠 GitHub 的排程也完整運作。
- Dependabot 每月檢查 uv 套件與 GitHub Actions 的更新（`.github/dependabot.yml`），各自合成一個 PR，新版發布滿 7 天才提議。
- GitHub Pages 的來源要設成 GitHub Actions。
- 改 workflow 後在本機用 actionlint 檢查。actionlint 1.7.12 還不認得 `ubuntu-26.04` 與 `concurrency.queue`，這兩項要忽略：

```sh
uvx --from actionlint-py actionlint -ignore 'label "ubuntu-26.04" is unknown' -ignore 'unexpected key "queue" for "concurrency" section'
```
