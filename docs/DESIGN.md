# 設計規則

starcore 是作者整理的 GitHub 項目評測文章站：每篇文章介紹一個值得收藏的 repo，附推薦程度、標籤與評語，日後需要類似功能時有依據可查。它和 starstrata（每日 GitHub 趨勢）、starfault（資安）是同一個家族，共用「地層儀表」的版面與元件，主色換成**琥珀金**，icon 是從地層鑽出來的一截岩芯。

**閱讀順序：**
1. 本頁的規則。
2. 頁面規格與驗收清單：[pages.md](pages.md)。
3. 文章格式、建置與網站資料：[DEVELOPMENT.md](DEVELOPMENT.md)。

視覺來自 Claude Design 的設計系統「地層儀表」，`web/` 是唯一的實作。

## 和 starstrata 的關係

- 相同：頁首（夜空底、四條地層線）、搜尋下拉、主題按鈕、分頁列、數字列、分段按鈕、卡片、空狀態、骨架、頁尾、返回還原、i18n 的做法、無障礙要求、系統字型、灰階與間距 token。
- 不同：
  - 主色 `accent` 由青綠換成琥珀金；頁首地層線與 icon 用 `brand-gold-*` 四色。
  - 沒有 `hot`（爆紅）。唯一的警示色是 `warn`，只用來表示「repo 已封存」。
  - 沒有圖表、走勢線、名次變化。
- 改共用元件時，先在 starstrata 改，再同步到這裡；兩邊的元件行為要一致。

## 技術限制

- 靜態網站，部署在 GitHub Pages。只用 HTML、CSS、原生 JavaScript：不用框架、沒有建置步驟、不載入外部字型或 CDN。
- 建置（Python）只有一個外部相依：markdown-it-py，用來把文章轉成 HTML。
- 主題預設跟隨 `prefers-color-scheme`，頁首按鈕可以固定成淺色或深色，存在 `localStorage['starcore-theme']`。
- 寬度支援 360px 到 2560px。介面語言在建置時決定（`zh-TW` 或 `en`），畫面上不提供切換。文章內容固定是繁中。
- 設計 token 在 `web/style.css` 開頭的 `:root`，淺色與深色主題各一組。

## 內容原則

- 介面文字全部放在 `i18n.js`，兩種語言的 key 必須完全一致。推薦程度、來源、標籤說明的文字來自 `data/tags.json`（取自 `tags.toml`），不寫在 `i18n.js`。
- 文章卡片顯示「標題」，repo 的 `owner/name` 用等寬字放在標題下方。標題和 repo 都可以斷行，不截斷。
- 標籤一律寫成 `#tag`（小寫、等寬感），旁邊的 `#` 用 `aria-hidden`。
- 數字千分位用 `en-US`；日期 `YYYY-MM-DD`；時間依 `meta.timezone` 換算。
- 空狀態與錯誤訊息要寫出原因，以及接下來可以做什麼。
- emoji 只出現在文章內容裡（段落標題），介面不用 emoji。

## 色彩

- 頁面底色 `bg`；卡片、面板用 `surface`；浮層用 `surface-raised` 加 `shadow-pop`。文字 `ink`，次要文字 `muted`。
- `accent` 只用在：選取狀態、主要數字、「必備」徽章、文章連結底線、目錄目前位置。淺色主題的 accent（`#b45309`）對白 5.0:1、對 `bg` 4.6:1，可以作文字；`brand-gold-400` 不可作文字。
- `warn` 只表示「repo 已封存」：卡片旗標、文章頁提醒條、repo 資訊卡的狀態。
- 推薦程度靠「填色＋點數＋文字」三者區分，不只靠顏色：

| 等級 | 樣式 | 點數 |
|---|---|---|
| 必備 | `accent` 實心、`on-accent` 文字 | ●●●● |
| 推薦 | `accent` 外框、`accent-soft` 底 | ●●●○ |
| 可參考 | `control-border` 外框 | ●●○○ |
| 觀望 | `control-border` 虛線外框、`muted` 文字 | ●○○○ |

## 版面

- 卡片格線 `repeat(auto-fill, minmax(320px, 1fr))`：1440px 排 4 欄，手機 1 欄。
- 文章頁：左欄內文最寬 `read-max`（76ch），右欄 240–300px 放 repo 資訊卡與目錄，桌面吸頂。1100px 以下改單欄，repo 資訊與目錄移到標題資訊下方、內文之前。
- 分頁列一律吸頂；列表的篩選列只在桌面吸頂。
- 斷點：720px 以下是手機版面；721 到 1100px 縮小搜尋框、文章頁改單欄。

## 狀態與互動

- 焦點：2px 的 `focus` 色實線外框，offset 2px。
- 返回：文章頁的返回按鈕等同瀏覽器上一頁，篩選、捲動位置、焦點、標籤面板開合都要還原。返回文字帶篩選條件，例如「返回收藏文章（ai）」。
- 載入：超過 150ms 才顯示骨架；讀取失敗時顯示錯誤並附「重試」。
- 鍵盤：`/` 聚焦搜尋；搜尋下拉 ↑↓ 選擇、Enter 開啟、Esc 關閉；標籤面板 Esc 關閉並把焦點還給「選擇標籤」。

## 圖示與品牌

- 正式 icon 與分享圖在 `assets/`。頁首 32×32，favicon 同檔。
- 介面圖示一律是 24 格線的 inline SVG，用 `currentColor`：搜尋、星號、返回、標籤、關閉、警告、主題（半圓、太陽、月亮）、GitHub（Octicons `mark-github`，MIT）。
- 「地質學家」bot 是三個專案共用的 Telegram bot，頭像不放在本 repo。
