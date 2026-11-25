# starcore

GitHub 項目評測文章站：把作者審過的文章建置成靜態網站，部署到 GitHub Pages。

動手前先讀 `docs/DEVELOPMENT.md` 的「開發環境」「相依套件」「測試規則」，提交前跑完其中的四項檢查。改了 `web/` 或 `src/starcore/site.py` 時，另外跑瀏覽器測試。設計規則見 `docs/DESIGN.md`，頁面規格與驗收清單見 `docs/pages.md`。

- 使用者文件是 `README.md`（英文）與 `README.zh-TW.md`（繁體中文），改一份時同步另一份。
- `docs/` 底下只寫繁體中文。
- `articles/` 是作者的文章，不替作者新增或改寫。測試用的示意文章在 `tests/fixtures/articles/`。
- 改了 `tags.toml` 後執行 `tools/sync_skill.py`；SKILL.md 的 sync 區塊不手改。
