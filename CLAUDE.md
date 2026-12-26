# starcore

GitHub 項目評測文章站：把作者審過的文章建置成靜態網站，部署到 GitHub Pages。

動手前先讀 `docs/DEVELOPMENT.md` 的「開發環境」「相依套件」「測試規則」，提交前跑完其中的四項檢查。改了 `web/`，或 `src/starcore/` 的 `site.py`、`site_page.py`、`build.py`、`render.py` 時，另外跑瀏覽器測試。設計規則見 `docs/DESIGN.md`，頁面規格與驗收清單見 `docs/pages.md`。

- 使用者文件是 `README.md`，只寫繁體中文。
- `docs/` 底下只寫繁體中文。
- `articles/` 是作者的文章：只在使用者要求時，依 `skills/starcore-article/SKILL.md` 新增或改寫；沒被要求不動。測試用的示意文章在 `tests/fixtures/articles/`。
- 改了 `tags.toml` 後執行 `tools/sync_skill.py`；SKILL.md 的 sync 區塊不手改。
- `web/shared/` 是三站共用的外殼，三站的內容相同，不在本站修改。
