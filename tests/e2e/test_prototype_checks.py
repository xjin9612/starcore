"""原型的 72 項瀏覽器檢查，以 fixture 文章建置的網站執行。

每個 assert 的訊息沿用原型測試的檢查名稱。資料見 tests/fixtures/ 與 conftest.py。
"""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from tests.e2e.conftest import (
    STARSTRATA_URL,
    OpenPage,
    Tracker,
    cards,
    expect_cards,
    fail_data,
    goto,
    hold_data,
    loaded,
)

pytestmark = pytest.mark.e2e

CJK = re.compile(r"[㐀-鿿＀-￯　-〿]")
# 英文介面檢查：文章標題、摘要、內文是作者寫的內容，不算介面文字。
NO_CJK_JS = """() => {
  const c = document.body.cloneNode(true);
  c.querySelectorAll('.name,.sum,.md,.toc ol,.a-head h2,.a-sum,.dd-name,.dd-snip')
    .forEach(e => e.remove());
  const attrs = [...c.querySelectorAll('[aria-label],[title],[placeholder]')].map(e =>
    ['aria-label', 'title', 'placeholder'].map(a => e.getAttribute(a)).join(' '));
  // 文章頁的 document.title 是文章標題（內容），只檢查後綴
  const title = location.hash.startsWith('#/a/')
    ? document.title.slice(document.title.lastIndexOf(' · ')) : document.title;
  return c.innerText + ' ' + attrs.join(' ') + ' ' + title;
}"""
# ---------------------------------------------------------------- 語言檔


def test_i18n_keys_match(page: Page, base_url: str) -> None:
    goto(page, base_url)
    diff = page.evaluate(
        "(() => { const a = Object.keys(I18N['zh-TW']), b = Object.keys(I18N.en);"
        " return [a.filter(k => !b.includes(k)), b.filter(k => !a.includes(k))]; })()"
    )
    assert diff == [[], []], f"語言檔 key 一致 {diff}"


# ---------------------------------------------------------------- 列表：數字、篩選、排序


def test_list_counts(page: Page, base_url: str) -> None:
    goto(page, base_url)
    assert cards(page) == 10, "列表 10 篇"
    kpi = page.inner_text(".kpis")
    assert "10" in kpi and "必備" in kpi and "已封存的項目" in kpi, "數字列"
    assert "共 10 篇" in page.inner_text("#hdrInfo"), "頁首文章數"


def test_rating_filter(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-rating="must"]')
    expect_cards(page, 2)
    assert page.url.endswith("#/?rating=must"), "依推薦程度篩選並寫進網址 " + page.url
    expect(page.locator(".summary-line")).to_contain_text("必備・共 2 篇")  # 條件摘要


def test_tag_panel(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-tagpanel="toggle"]')
    expect(page.locator("#tagPanel")).to_be_visible()  # 開啟標籤面板
    assert page.locator('#tagPanel .tchip[data-tag="vue"]').is_disabled(), "沒有文章的標籤不能選"
    page.click('#tagPanel [data-tag="python"]')
    expect_cards(page, 4)
    assert "tags=python" in page.url, "選標籤 python"
    page.click('#tagPanel [data-tag="ai"]')
    expect(page).to_have_url(re.compile(r"tags=python,ai"))
    expect_cards(page, 4)  # 多個標籤取交集
    assert page.locator("#tagPanel").is_visible(), "更新後面板保持開啟"
    page.keyboard.press("Escape")
    expect(page.locator("#tagPanel")).to_be_hidden()  # Esc 關閉面板
    page.click('.sel-tag[data-tag="python"]')
    expect(page).to_have_url(re.compile(r"#/\?tags=ai$"))  # 移除已選標籤
    page.click('[data-tagpanel="toggle"]')
    assert page.locator('#tagPanel [data-tag="java"]').is_disabled(), "加上後會沒有結果的標籤不能選"


def test_empty_filter_and_clear(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?tags=vue")
    assert cards(page) == 0 and page.locator(".empty").count() == 1, "沒有符合條件時顯示空狀態"
    page.click(".empty [data-clear]")
    expect_cards(page, 10)
    assert page.url.endswith("#/"), "清除全部條件"


def test_card_tag_filters(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.locator('.card [data-tag="devops"]').first.click()
    expect_cards(page, 2)
    assert "tags=devops" in page.url, "點卡片上的標籤篩選"


def test_sort(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-sort="stars"]')
    expect(page.locator('[data-sort="stars"]')).to_have_attribute("aria-pressed", "true")
    stars = page.evaluate(
        "[...document.querySelectorAll('#view .card .stars span[aria-hidden]')]"
        ".map(e => +e.textContent.replace(/,/g, ''))"
    )
    assert len(stars) == 10 and stars == sorted(stars, reverse=True), f"依 star 排序 {stars[:4]}"
    page.click('[data-sort="rating"]')
    expect(page.locator('[data-sort="rating"]')).to_have_attribute("aria-pressed", "true")
    assert "必備" in page.locator("#view .card .rating").first.inner_text(), "依推薦程度排序"


def test_invalid_conditions_are_ignored(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?tags=nope&rating=bad")
    assert page.url.endswith("#/") and cards(page) == 10, "網址裡不存在的條件被忽略"


# ---------------------------------------------------------------- 文章頁、返回還原


def test_article_and_back(open_page: OpenPage, base_url: str) -> None:
    page = open_page(1440, 700)
    goto(page, base_url + "#/?tags=ai")
    page.evaluate("window.scrollTo(0, 400)")
    page.wait_for_function("scrollY > 0")
    sy = page.evaluate("scrollY")
    link = page.locator("#view .card .name a").nth(4)
    href = link.get_attribute("href")
    link.click()
    expect(page.locator(".a-head h2")).to_be_visible()
    loaded(page)
    assert "/a/" in page.url, "開啟文章"
    back = page.inner_text(".back")
    assert "收藏文章（ai）" in back.replace(" ", ""), "返回文字含篩選條件 " + back
    assert page.locator(".md h3").count() >= 6, "內文標題層級"
    assert page.locator(".md h1, .md h2").count() == 0, "內文標題層級"
    assert page.locator(".toc a").count() == page.locator(".md h3[id]").count(), "目錄與段落一致"
    assert page.locator(".repo-card dd").count() == 5, "repo 資訊卡"
    page.click(".back")
    expect(page).to_have_url(re.compile(r"#/\?tags=ai$"))  # 返回後篩選還原
    loaded(page)
    page.wait_for_function(f"Math.abs(scrollY - {sy}) < 2")  # 返回後捲動還原
    assert abs(page.evaluate("scrollY") - sy) < 2, "返回後捲動還原"
    assert page.evaluate("document.activeElement.getAttribute('href')") == href, "返回後焦點還原"


def test_direct_article_link(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/nginx/nginx")
    assert "前往收藏文章" in page.inner_text(".back"), "直接開啟時的返回連結"


def test_article_links(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/nginx/nginx")
    strata = page.locator('.info a[href*="starstrata"]')
    assert strata.count() == 1, "starstrata 有追蹤時附連結"
    assert strata.get_attribute("href") == STARSTRATA_URL + "#/repo/nginx/nginx"
    assert page.locator('.md a[target="_blank"][rel~="noopener"]').count() >= 1, "外部連結另開分頁"
    goto(page, base_url + "#/a/example-org/legacy-sync")
    assert page.locator('.info a[href*="starstrata"]').count() == 0, "沒有追蹤時不附連結"


def test_toc_jumps_without_changing_url(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/nginx/nginx")
    target = page.locator(".toc a").nth(5)
    toc_id = target.get_attribute("data-toc")
    target.click()
    page.wait_for_function(f"document.activeElement.id === {toc_id!r}")
    assert page.url.endswith("#/a/nginx/nginx"), "目錄跳到段落且不改網址"


def test_archived_note(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/example-org/legacy-sync")
    assert page.locator(".archived-note").count() == 1, "已封存的提醒"
    assert "已封存" in page.inner_text(".repo-card"), "已封存的提醒"


def test_case_insensitive_article_url(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/NGINX/NGINX")
    assert page.inner_text(".a-head h2") == "NGINX", "網址大小寫不同也找得到"


def test_article_not_found(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/no/such")
    assert "找不到這篇文章" in page.inner_text("#view"), "找不到文章"


def test_related_articles(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/obra/superpowers")
    assert page.locator(".related .card").count() >= 1, "相關文章"


# ---------------------------------------------------------------- 標籤頁與搜尋


def test_tags_page_and_search(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/tags")
    assert page.locator(".tag-cat").count() == 6, "標籤分類"
    page.click('.tag-card a[href$="tags=python"]')
    expect_cards(page, 4)
    assert page.url.endswith("#/?tags=python"), "從標籤頁進入列表"

    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator(".dd-item").first).to_be_visible()  # 名稱搜尋
    page.fill("#q", "")
    page.keyboard.type("#self-hosted")
    expect(page.locator(".dd-item")).to_have_count(3)  # 標籤搜尋
    page.fill("#q", "")
    page.keyboard.type("反向代理")
    expect(page.locator(".dd-snip mark").first).to_be_visible()  # 摘要／內文搜尋顯示片段
    page.keyboard.press("Enter")
    expect(page).to_have_url(re.compile(r"#/a/"))  # 搜尋開啟文章


def test_theme_cycle(page: Page, base_url: str) -> None:
    goto(page, base_url)
    themes = []
    for _ in range(3):
        page.click("#themeBtn")
        themes.append(page.evaluate("document.documentElement.dataset.theme ?? null"))
    assert themes == ["light", "dark", None], "主題循環"


# ---------------------------------------------------------------- 狀態


def test_state_empty(page: Page, server_url: str) -> None:
    goto(page, server_url + "empty-zh/#/")
    assert "還沒有收藏文章" in page.inner_text("#view"), "狀態 empty"


def test_state_loading(page: Page, base_url: str) -> None:
    hold_data(page)
    page.goto(base_url + "#/")
    expect(page.locator(".sk-card").first).to_be_attached()  # 狀態 loading


def test_state_error(page: Page, base_url: str, trackers: dict[Page, Tracker]) -> None:
    fail_data(page)
    page.goto(base_url + "#/")
    expect(page.locator("#view")).to_contain_text("資料讀取失敗")  # 狀態 error
    trackers[page].errors.clear()  # app.js 以 console.error 記下讀取失敗


# ---------------------------------------------------------------- 英文介面

EN_CASES = [
    ("#/", "normal"),
    ("#/", "empty"),
    ("#/", "error"),
    ("#/?tags=ai&rating=rec", "normal"),
    ("#/tags", "normal"),
    ("#/a/nginx/nginx", "normal"),
    ("#/a/example-org/legacy-sync", "normal"),
    ("#/a/no/such", "normal"),
]


@pytest.mark.parametrize(("route", "state"), EN_CASES)
def test_english_has_no_chinese(
    page: Page, server_url: str, trackers: dict[Page, Tracker], route: str, state: str
) -> None:
    site = "empty-en" if state == "empty" else "en"
    if state == "error":
        fail_data(page)
    goto(page, f"{server_url}{site}/{route}")
    if route == "#/" and state == "normal":
        page.click('[data-tagpanel="toggle"]')
        expect(page.locator("#tagPanel")).to_be_visible()
    bad = sorted(set(CJK.findall(page.evaluate(NO_CJK_JS))))
    assert not bad, f"英文版殘留中文 {route} {state}: {''.join(bad)[:40]}"
    if state == "error":
        trackers[page].errors.clear()


# ---------------------------------------------------------------- 寬度


@pytest.mark.parametrize("route", ["#/", "#/tags", "#/a/firecrawl/firecrawl"])
@pytest.mark.parametrize("width", [360, 390, 768, 1100, 1440, 2560])
def test_no_horizontal_scroll(open_page: OpenPage, base_url: str, width: int, route: str) -> None:
    page = open_page(width, 800, "dark" if width < 500 else "light")
    goto(page, base_url + route)
    if route == "#/":
        page.click('[data-tagpanel="toggle"]')
        expect(page.locator("#tagPanel")).to_be_visible()
    sw = page.evaluate("document.documentElement.scrollWidth")
    assert sw <= width, f"{width}px 無橫向捲動 {route} {sw}"
