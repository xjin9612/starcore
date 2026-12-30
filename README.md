<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="starcore">
</p>

<h1 align="center">starcore</h1>

<p align="center">
  <a href="https://github.com/xjin9612/starcore/actions/workflows/ci.yml"><img src="https://github.com/xjin9612/starcore/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
</p>

starcore 是值得收藏的 GitHub 項目評測文章站。每篇文章介紹一個 repo，附推薦程度、標籤與評語，日後需要類似功能時有依據可查。它和 [starstrata](https://github.com/xjin9612/starstrata)（每日 GitHub 趨勢）是同一個家族。

**網站：<https://xjin9612.github.io/starcore/>**（介面與文章皆為繁體中文）

- 收藏文章頁：卡片與列表兩種檢視、四級推薦程度、標籤交集篩選、搜尋、三種排序；標籤總覽；文章頁有目錄、repo 資訊卡與相關文章。
- repo 資訊（star、語言、授權、最後 push、是否封存）每天從 GitHub 抓取並 commit 到 `repo_meta.json`，文章裡不寫會過期的數字。
- starstrata 有追蹤的文章附上它的 repo 頁連結；在 starstrata 最新 Trending 榜（日榜、週榜、月榜）上的 repo 標示「Trending」。
- 每篇新文章發一則 Telegram 訊息。介面可選繁體中文或英文，有淺色與深色主題。
- 全部在 GitHub Actions 與 GitHub Pages 上執行，不需要伺服器。

## 撰寫文章

1. 在這個 repo 開啟 Claude Code，貼上要收藏的 repo 連結，請它寫文章。它依 [`starcore-article` skill](skills/starcore-article/SKILL.md) 撰寫，skill 規定檔頭欄位、七段大綱與標籤詞彙。
2. 審過內容後存成 `articles/<owner>/<name>.md`，owner 與 name 照 GitHub 原樣。
3. push 到 `main`。建置時驗證每個欄位；文章有錯誤時 CI 失敗並列出每個錯誤，不會部署。

推薦程度、來源與標籤的唯一來源是 `tags.toml`。修改後執行 `uv run python tools/sync_skill.py` 更新 skill。兩者不一致時 CI 失敗。

## 部署自己的版本

1. Fork 這個 repo 並保持公開。Actions 分頁要求啟用 workflow 時，選擇啟用。
2. 刪除 `articles/` 裡的文章（原作者的評測），並把 `repo_meta.json` 清成 `{}`。
3. 在 `config.toml` 把 `site.url` 設成 `https://<你的帳號>.github.io/<repo>/`；設成 `""` 時 Telegram 訊息不附文章連結，分享標籤也不附網址與圖片。`site.locale` 設成 `en` 可改用英文介面。`starstrata.url` 設成要讀取的 starstrata 網站，設成 `""` 則不讀取，頁尾也不列出。`starfault.url` 是頁尾家族連結用的 starfault 網站，設成 `""` 則不列出。頁尾的 GitHub 專案連結會自動填入。
4. 在 Settings → Pages → Build and deployment，把 Source 設成 **GitHub Actions**。
5. `Site` workflow 會以 `github-actions[bot]` 把 `repo_meta.json` commit 到 `main`。若 `main` 有 ruleset 保護，要允許這個 push，例如不要求它走 pull request。
6. 選用：設定 [Telegram](#telegram)。

`Site` workflow 在每次 push 到 `main`、每天 UTC 23:41（`Asia/Taipei` 07:41）執行，也可以在 Actions 分頁手動執行。GitHub 負載高時會[延後排程的執行](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)；要準時更新時，用外部的 cron 服務[觸發 `Site`](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event)，GitHub 的排程留作備援，重複執行不會重發通知。每次執行：

- 執行靜態檢查與單元測試，失敗時停止；
- 抓取 repo 資訊並 commit `repo_meta.json`（push 時只查新文章）；
- 建置網站並部署到 GitHub Pages；
- push 時，每篇新文章發一則 Telegram 訊息。

## Telegram

在 Settings → Secrets and variables → Actions 建立：

| 名稱 | 種類 | 用途 |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Secret | 向 [@BotFather](https://t.me/BotFather) 取得的 bot token |
| `TELEGRAM_CHAT_ID` | Secret | 接收訊息的聊天 |
| `TELEGRAM_THREAD_ID` | Variable | 選用。開啟 Topics 的群組裡的主題 ID |

沒有兩個 secret 時不發送。沒有 `TELEGRAM_THREAD_ID` 時發到 General。值不是正整數時，即使沒有設定 secrets，`notify` 也以結束碼 `2` 結束，不發送任何訊息。查詢 chat ID 與主題 ID 的方法見 [starstrata 的 README](https://github.com/xjin9612/starstrata/blob/main/README.zh-TW.md#telegram)。

修改既有文章不發訊息。

## 設定

`config.toml` 每個鍵都有註解。未知的鍵與不合法的值會讓執行以結束碼 `2` 停止。

| 鍵 | 控制 |
|---|---|
| `site.locale` | 介面語言：`zh-TW` 或 `en` |
| `site.timezone` | 網站顯示時間用的時區 |
| `site.url` | 分享標籤與 Telegram 連結用的網站網址 |
| `starstrata.url` | 讀取追蹤與 Trending 資料的 starstrata 網站，也用在頁尾的家族連結 |
| `starfault.url` | 頁尾家族連結的 starfault 網站 |

執行時間是 `.github/workflows/site.yml` 的 `cron` 那一行。

## 在本機執行

安裝 Python 3.14 與 [uv](https://docs.astral.sh/uv/)，再執行：

```sh
uv sync --locked
uv run starcore site                          # 驗證文章並把網站建置到 _site/
python3 -m http.server -d _site 8000          # 在 http://localhost:8000 預覽
GITHUB_TOKEN=<token> uv run starcore meta     # 抓取 repo 資訊寫入 repo_meta.json
```

`starcore notify --before <commit> --after <commit>` 發送兩個 commit 之間新增文章的訊息，需要 `TELEGRAM_BOT_TOKEN` 與 `TELEGRAM_CHAT_ID`。

| 結束碼 | 意義 |
|---|---|
| `0` | 成功 |
| `1` | 部分 repo 查詢失敗（其他照常寫入），或部分 Telegram 訊息發送失敗（其他照常發送） |
| `2` | 設定、`tags.toml`、`repo_meta.json`、文章或環境變數有錯誤，輸出目錄不能取代或寫檔失敗，或 `notify` 的 git 錯誤；沒有寫入任何東西 |

## 隱私與安全

- token：workflow 使用 GitHub Actions 提供的 `GITHUB_TOKEN`，Telegram 的 bot token 與 chat ID 從 repo secrets 讀取。token 不會寫進 log 或錯誤訊息。
- 公開的資料：網站、文章與 `repo_meta.json` 都是公開的。建置時也會讀取 starstrata 公開的資料檔。
- 權限：workflow 預設只能讀取 repo。`meta` job 可以寫入內容，用來 commit `repo_meta.json`。`deploy` job 可以寫入 Pages 並取得 OIDC token，這是 GitHub Pages 部署的要求。
- 瀏覽器端：網站不從其他主機載入任何東西，也沒有分析工具。主題與檢視方式（卡片或列表）的選擇存在 `localStorage`，頁面狀態存在 `sessionStorage`。

## 已知限制

- 公開 repo 連續 60 天沒有活動時，GitHub 會[停用排程](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。排程停止時，到 Actions 分頁重新啟用。
- repo 資訊在每日排程與手動執行時更新；push 時只查新文章。
- 只支援繁體中文寫作：文章、文章 skill、欄位值（例如 `rating: 推薦`）與命令列訊息都是繁體中文，`site.locale` 只切換網站介面。內文不能放圖片。
- push 建置失敗時，那次新增的文章不發訊息，修正後的 push 也不會補發。重跑 workflow 會重複發送。
- `check` 取 checkout 當下 `main` 最新的 commit。若這時已有另一個 push 帶入錯誤文章，整次建置會失敗。修正的 push 只通知自己新增的文章。
- 通知內容取自建置版本。原始 push 新增的文章若已撤回或搬離原路徑，該次通知會略過它。
- Telegram 訊息之間間隔 3 秒，避開 Telegram 對群組約每分鐘 20 則的[上限](https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this)。仍然發送失敗的訊息不會補發。
- 搬移文章時同時大幅改寫，會被當成新文章並發送訊息。

## 開發

開發環境、測試與資料格式見 [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)。

## 授權

[MIT](LICENSE)
