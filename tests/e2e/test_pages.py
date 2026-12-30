"""列表、文章頁、標籤頁、搜尋、主題、載入狀態、英文介面與寬度的瀏覽器檢查。

以 fixture 文章建置的網站執行，資料見 tests/fixtures/ 與 conftest.py。
"""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import timedelta
from typing import Any

import pytest
from playwright.sync_api import Page, Route, expect

from tests.e2e.conftest import (
    LIST_VIEW,
    NOW,
    OpenPage,
    Tracker,
    cards,
    expect_cards,
    fail_data,
    goto,
    hold_data,
    kpi_values,
    loaded,
    next_frames,
    patch_json,
)
from tests.support import STARFAULT_URL, STARSTRATA_URL

pytestmark = pytest.mark.e2e

CJK = re.compile(r"[㐀-鿿＀-￯　-〿]")
# 英文介面檢查：文章標題、摘要、內文是作者寫的內容，不算介面文字。
NO_CJK_JS = """() => {
  const c = document.body.cloneNode(true);
  c.querySelectorAll('.name,.sum,.md,.toc ol,.a-head h1,.a-mini-title,.a-sum,.dd-name,.dd-snip')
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
    expect(page.locator(".kpi dt")).to_have_text(
        ["收藏文章", "必備", "近 30 天新增", "已封存的項目"]
    )
    # 近 30 天：NOW 是 2026-11-25，2026-10-20 的 OpenSRE 與 2025 年的 legacy-sync 不算
    assert kpi_values(page) == ["10", "2", "8", "1"]
    assert page.inner_text("#hdrInfo") == "最新 2026-11-24", "頁首只有最新日期"


def test_rating_filter(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-rating="must"]')
    expect_cards(page, 2)
    assert page.url.endswith("#/?rating=must"), "依推薦程度篩選並寫進網址 " + page.url
    expect(page.locator(".summary-line")).to_contain_text("必備・共 2 篇")


@pytest.mark.parametrize(
    ("sort", "text"),
    [
        ("new", "依發現日期由新到舊"),
        ("rating", "依推薦程度，同級再依最新"),
        ("stars", "依 star 數由多到少"),
    ],
)
def test_summary_names_the_sort_order(page: Page, base_url: str, sort: str, text: str) -> None:
    goto(page, base_url + ("" if sort == "new" else f"#/?sort={sort}"))
    expect(page.locator(".summary-line")).to_have_text(f"共 10 篇・{text}")


def test_list_page_cards(open_page: OpenPage, server_url: str) -> None:
    page = open_page(2560, 900)
    goto(page, f"{server_url}zh/#/")
    expect_cards(page, 10)
    xs = page.evaluate(
        "new Set([...document.querySelectorAll('#listItems > li')]"
        ".map(e => e.getBoundingClientRect().left)).size"
    )
    assert xs == 4, "卡片格線最多 4 欄"
    head, filters, tail = (
        page.locator(s).bounding_box() for s in (".head", "#filters", ".head-tail")
    )
    assert head and filters and tail
    assert head["y"] + head["height"] == filters["y"], "篩選列接在標題下方"
    assert filters["y"] + filters["height"] == tail["y"], "筆數接在篩選列下方"
    expect(page.locator(".head-desc")).to_have_text("值得收藏的 repo，附推薦程度與評語。")
    expect(page.locator(".kpis")).to_have_css("display", "grid")
    expect(page.locator(".kpis")).to_have_css("column-gap", "1px")
    root = "getComputedStyle(document.documentElement).getPropertyValue"
    bg = page.evaluate(f"{root}('--bg').trim()")
    expect(page.locator(".tab .badge")).to_have_css("background-color", _rgb(bg))
    page.locator("#listItems .card").first.hover()
    card = page.locator("#listItems .card").first
    hover = page.evaluate(f"{root}('--hover').trim()")
    expect(card).to_have_css("background-color", _rgb(hover))
    expect(card.locator(".name a")).to_have_css("text-decoration-line", "underline")


def _rgb(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    return "rgb({}, {}, {})".format(*(int(h[i : i + 2], 16) for i in (0, 2, 4)))


def test_tag_panel(page: Page, base_url: str) -> None:
    goto(page, base_url)
    toggle = page.locator('[data-tagpanel="toggle"]')
    expect(toggle).to_have_attribute("aria-controls", "tagPanel")
    toggle.click()
    expect(page.locator("#tagPanel")).to_be_visible()
    assert page.locator('#tagPanel .tchip[data-tag="vue"]').is_disabled(), "沒有文章的標籤不能選"
    page.click('#tagPanel [data-tag="ai"]')
    expect_cards(page, 7)
    assert page.url.endswith("#/?tags=ai"), "選標籤 ai"
    page.click('#tagPanel [data-tag="self-hosted"]')
    expect(page).to_have_url(re.compile(r"#/\?tags=ai,self-hosted$"))
    expect_cards(page, 2)
    assert page.locator("#tagPanel").is_visible(), "更新後面板保持開啟"
    page.keyboard.press("Escape")
    expect(page.locator("#tagPanel")).to_be_hidden()
    page.click('.sel-tag[data-tag="ai"]')
    expect(page).to_have_url(re.compile(r"#/\?tags=self-hosted$"))
    expect_cards(page, 3)
    toggle.click()
    assert page.locator('#tagPanel [data-tag="cpp"]').is_disabled(), "加上後會沒有結果的標籤不能選"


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


def test_card_tags_whitespace_opens_article(page: Page, base_url: str) -> None:
    """點擊卡片標籤列右側空白處不會被擋住，可開啟文章。"""
    goto(page, base_url)
    first = page.locator("#listItems .card").first
    tags_box = first.locator(".tags").bounding_box()
    href = first.locator(".name a").get_attribute("href")
    assert tags_box and href
    page.mouse.click(tags_box["x"] + tags_box["width"] - 4, tags_box["y"] + tags_box["height"] / 2)
    expect(page).to_have_url(re.compile(re.escape(href) + "$"))


def test_tag_panel_opens_in_place_while_scrolled(open_page: OpenPage, base_url: str) -> None:
    """捲動到清單中段後開啟標籤面板，面板在吸頂列內展開且維持閱讀位置。"""
    page = open_page(1440, 600)
    open_many(page, base_url)
    page.evaluate("window.scrollTo(0, 600)")
    page.wait_for_function("window.scrollY >= 550")
    before_scroll = page.evaluate("window.scrollY")
    anchor_card = page.locator("#listItems .card").nth(7)
    before_card = anchor_card.bounding_box()
    box = page.locator('[data-tagpanel="toggle"]').bounding_box()
    assert before_card and box
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    panel = page.locator("#tagPanel")
    expect(panel).to_be_visible()
    after_card = anchor_card.bounding_box()
    panel_box = panel.bounding_box()
    assert after_card and panel_box
    assert abs(after_card["y"] - before_card["y"]) < 5
    assert panel_box["y"] >= 0 and panel_box["y"] + panel_box["height"] <= 600
    close_box = page.locator('[data-tagpanel="close"]').bounding_box()
    assert close_box
    page.mouse.click(
        close_box["x"] + close_box["width"] / 2, close_box["y"] + close_box["height"] / 2
    )
    expect(panel).to_be_hidden()
    assert abs(page.evaluate("window.scrollY") - before_scroll) < 5


# 焦點元素的上緣與吸頂區（分頁列與篩選列，含展開的標籤面板）下緣的距離
FOCUS_BELOW_STICKY_JS = """() => document.activeElement.getBoundingClientRect().top
  - document.querySelector('#filters').getBoundingClientRect().bottom"""


def test_keyboard_focus_is_not_hidden_under_the_stuck_tag_panel(
    open_page: OpenPage, base_url: str
) -> None:
    page = open_page(1440, 900)
    open_many(page, base_url)
    page.evaluate("window.scrollTo(0, 1200)")
    page.wait_for_function("document.querySelector('#filters').classList.contains('is-stuck')")
    page.click('[data-tagpanel="toggle"]')
    expect(page.locator("#tagPanel")).to_be_visible()
    start = page.evaluate("""() => {
      const bottom = document.querySelector('#filters').getBoundingClientRect().bottom;
      const links = [...document.querySelectorAll('#listItems .name a')];
      return links.findIndex(a => a.getBoundingClientRect().top > bottom);
    }""")
    assert start > 0
    page.locator("#listItems .name a").nth(start).focus()
    for _ in range(12):
        page.keyboard.press("Shift+Tab")
        gap = page.evaluate(FOCUS_BELOW_STICKY_JS)
        assert gap >= 0, page.evaluate("document.activeElement.outerHTML.slice(0, 120)")


# 標籤面板可視範圍內（不含吸底的完成列）最後一個可選的標籤
LAST_VISIBLE_CHIP_JS = """() => {
  const tp = document.querySelector('#tagPanel').getBoundingClientRect();
  const foot = document.querySelector('#tagPanel .tp-foot').getBoundingClientRect();
  return [...document.querySelectorAll('#tagPanel .tchip:not(:disabled)')].filter(c => {
    const r = c.getBoundingClientRect();
    return r.top >= tp.top && r.bottom <= Math.min(tp.bottom, foot.top);
  }).at(-1)?.dataset.tag;
}"""

CHIP_IN_PANEL_JS = """tag => {
  const tp = document.querySelector('#tagPanel').getBoundingClientRect();
  const foot = document.querySelector('#tagPanel .tp-foot').getBoundingClientRect();
  const r = document.querySelector(`#tagPanel [data-tag="${tag}"]`).getBoundingClientRect();
  return r.top >= tp.top && r.bottom <= Math.min(tp.bottom, foot.top);
}"""


def test_choosing_a_tag_keeps_the_stuck_panel_scroll_position(
    open_page: OpenPage, base_url: str
) -> None:
    page = open_page(1440, 600)
    open_many(page, base_url)
    page.evaluate("window.scrollTo(0, 600)")
    page.wait_for_function("document.querySelector('#filters').classList.contains('is-stuck')")
    page.click('[data-tagpanel="toggle"]')
    panel = page.locator("#tagPanel")
    expect(panel).to_be_visible()
    panel.evaluate("p => { p.scrollTop = p.scrollHeight; }")
    tag = page.evaluate(LAST_VISIBLE_CHIP_JS)
    assert tag
    chip = page.locator(f'#tagPanel [data-tag="{tag}"]')
    chip.focus()
    page.keyboard.press("Enter")
    expect(chip).to_have_attribute("aria-pressed", "true")
    expect(chip).to_be_focused()
    assert page.evaluate(CHIP_IN_PANEL_JS, tag)


def test_focusing_more_button_does_not_auto_load(open_page: OpenPage, base_url: str) -> None:
    """聚焦在顯示更多按鈕上時不自動載入，避免焦點掉回 body。"""
    page = open_page(1440, 600)
    open_many(page, base_url)
    expect_cards(page, 24)
    page.focus("#moreBtn")
    page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    expect_cards(page, 24)
    assert page.evaluate("document.activeElement.id") == "moreBtn"
    page.keyboard.press("Enter")
    expect_cards(page, 48)


def test_filter_change_scrolls_to_list_top(open_page: OpenPage, base_url: str) -> None:
    """捲動到清單中段切換篩選時，畫面捲回清單開頭。"""
    page = open_page(1440, 600)
    open_many(page, base_url)
    page.evaluate("window.scrollTo(0, 900)")
    page.wait_for_function("window.scrollY > 500")
    page.click('[data-rating="must"]')
    expect(page).to_have_url(re.compile(r"#/\?rating=must$"))
    assert page.evaluate("window.scrollY") < 350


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


@pytest.mark.parametrize(
    ("route", "clean", "count"),
    [
        ("#/?tags=nope&rating=bad", "#/", 10),
        ("#/?rating=constructor", "#/", 10),
        ("#/?tags=__proto__", "#/", 10),
        ("#/?tags=toString,ai", "#/?tags=ai", 7),
        ("#/?recent=7&archived=yes", "#/", 10),
        ("#/?recent=30&archived=1&tags=nope", "#/?recent=30&archived=1", 0),
    ],
)
def test_invalid_conditions_are_ignored(
    page: Page, base_url: str, route: str, clean: str, count: int
) -> None:
    goto(page, base_url + route)
    expect_cards(page, count)
    assert page.url.endswith(clean), "網址裡不存在的條件被忽略 " + page.url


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
    expect(page.locator(".a-head h1")).to_be_visible()
    loaded(page)
    assert "/a/" in page.url, "開啟文章"
    back = page.inner_text(".back")
    assert "收藏文章（ai）" in back.replace(" ", ""), "返回文字含篩選條件 " + back
    assert page.locator(".md h2").count() >= 6, "內文標題層級"
    assert page.locator(".md h1").count() == 0, "內文標題層級"
    assert page.locator(".toc a").count() == page.locator(".md h2[id]").count(), "目錄與段落一致"
    assert page.locator(".repo-card dd").count() == 5, "repo 資訊卡"
    page.click(".back")
    expect(page).to_have_url(re.compile(r"#/\?tags=ai$"))
    loaded(page)
    page.wait_for_function(f"Math.abs(scrollY - {sy}) < 2")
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


def test_starstrata_link_uses_its_spelling(page: Page, base_url: str) -> None:
    """starstrata 的詳細頁網址區分大小寫。"""

    def change(data: Any) -> Any:
        for item in data["items"]:
            if item["repo"] == "nginx/nginx":
                item["starstrata_repo"] = "NGINX/nginx"
        return data

    patch_json(page, "articles", change)
    goto(page, base_url + "#/a/nginx/nginx")
    strata = page.locator('.info a[href*="starstrata"]')
    assert strata.get_attribute("href") == STARSTRATA_URL + "#/repo/NGINX/nginx"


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
    goto(page, base_url + "#/a/nginx/nginx")
    assert page.locator(".archived-note").count() == 0, "沒有封存時不顯示提醒"


def test_case_insensitive_article_url(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/NGINX/NGINX")
    assert page.inner_text(".a-head h1") == "NGINX", "網址大小寫不同也找得到"


def test_article_not_found(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/no/such")
    assert "找不到這篇文章" in page.inner_text("#view"), "找不到文章"


@pytest.mark.parametrize(
    ("repo", "titles"),
    [
        # 共用 2 個以上非狀態標籤的有 4 篇，依推薦程度、發現日期取前 3 篇
        ("Tracer-Cloud/opensre", ["Firecrawl", "MiniMind", "last30days-skill"]),
        # 和 opensre、last30days-skill 只共用 ai 與狀態標籤 beta，不算相關
        ("obra/superpowers", ["diagram-design"]),
        ("nginx/nginx", []),
    ],
)
def test_related_articles(page: Page, base_url: str, repo: str, titles: list[str]) -> None:
    goto(page, base_url + "#/a/" + repo)
    names = page.locator(".related .card .name").all_inner_texts()
    assert [n.split("：")[0] for n in names] == titles, "相關文章"
    expect(page.locator(".related")).to_have_count(1 if titles else 0)


# ---------------------------------------------------------------- 標籤頁與搜尋


def test_tags_page_and_search(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/tags")
    assert page.locator(".tag-cat").count() == 6, "標籤分類"
    page.click('.tag-card a[href$="tags=python"]')
    expect_cards(page, 4)
    assert page.url.endswith("#/?tags=python"), "從標籤頁進入列表"

    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator(".dd-item").first).to_be_visible()
    page.fill("#q", "")
    page.keyboard.type("#self-hosted")
    expect(page.locator(".dd-item")).to_have_count(3)
    page.fill("#q", "")
    page.keyboard.type("反向代理")
    expect(page.locator(".dd-snip mark").first).to_be_visible()
    page.keyboard.press("Enter")
    expect(page).to_have_url(re.compile(r"#/a/"))


def dd_names(page: Page) -> list[str]:
    return page.locator(".dd-item .dd-name").all_inner_texts()


def test_search_body_text_shows_snippet(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click("#q")
    page.keyboard.type("playwright")
    expect(page.locator(".dd-item")).to_have_count(1)
    assert dd_names(page) == ["Firecrawl"]
    expect(page.locator(".dd-snip mark")).to_have_text(re.compile("^playwright$", re.I))


def test_search_ranking(page: Page, base_url: str) -> None:
    """每一級各放一篇，推薦程度與日期都和級別的順序相反。"""

    def rank(data: Any) -> Any:
        for item in data["items"]:
            if item["repo"] == "example-org/legacy-sync":
                item["title"] = "API sync"
            elif item["repo"] == "Tracer-Cloud/opensre":
                item["title"] = "OpenSRE API"
            elif item["repo"] == "jingyaogong/minimind":
                item["summary"] += "，附 API"
        return data

    def body(data: Any) -> Any:
        for item in data["items"]:
            if item["repo"] == "obra/superpowers":
                item["text"] += " API"
        return data

    patch_json(page, "articles", rank)
    patch_json(page, "search", body)
    goto(page, base_url)
    page.click("#q")
    page.keyboard.type("api")
    expect(page.locator(".dd-item")).to_have_count(5)
    names = [n.split("：")[0] for n in dd_names(page)]
    assert names == ["API sync", "OpenSRE API", "Firecrawl", "MiniMind", "superpowers"]
    # 同一級依推薦程度，再依發現日期
    page.fill("#q", "ai")
    expect(page.locator(".dd-item")).to_have_count(7)
    assert [n.split("：")[0] for n in dd_names(page)] == [
        "superpowers",
        "Firecrawl",
        "diagram-design",
        "MiniMind",
        "last30days-skill",
        "CLI-Anything",
        "OpenSRE API",
    ]


def test_search_text_loads_on_first_search(page: Page, base_url: str) -> None:
    requested: list[str] = []
    page.on("request", lambda r: requested.append(r.url))
    goto(page, base_url)
    assert not any(u.endswith("/data/search.json") for u in requested), "列表頁不讀內文"
    page.click("#q")
    page.keyboard.type("playwright")
    expect(page.locator(".dd-item")).to_have_count(1)
    assert sum(u.endswith("/data/search.json") for u in requested) == 1


def test_search_without_search_text_still_finds_titles(
    page: Page, base_url: str, trackers: dict[Page, Tracker]
) -> None:
    page.route("**/data/search.json", lambda route: route.abort())
    goto(page, base_url)
    expect_cards(page, 10)
    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator(".dd-item")).to_have_count(1)
    assert dd_names(page) == ["NGINX"]
    note = page.locator("#qFoot .dd-note")
    expect(note.locator("span")).to_have_text("內文搜尋暫時無法使用")
    expect(note.locator("#qRetry")).to_have_text("重試")
    page.fill("#q", "playwright")
    expect(page.locator(".dd-empty")).to_have_text("找不到符合「playwright」的文章")
    expect(note).to_be_visible()
    page.unroute("**/data/search.json")
    page.click("#qRetry")
    expect(page.locator(".dd-item")).to_have_count(1)
    assert dd_names(page) == ["Firecrawl"]
    expect(note).to_have_count(0)
    expect(page.locator("#q")).to_be_focused()
    trackers[page].failed.clear()


def test_search_with_malformed_search_text_still_finds_titles(page: Page, base_url: str) -> None:
    page.route("**/data/search.json", lambda route: route.fulfill(json={}))
    goto(page, base_url)
    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator(".dd-item")).to_have_count(1)
    expect(page.locator("#qFoot .dd-note span")).to_have_text("內文搜尋暫時無法使用")


def test_search_with_malformed_articles_shows_the_error(
    page: Page, base_url: str, trackers: dict[Page, Tracker]
) -> None:
    patch_json(page, "articles", lambda data: {})
    goto(page, base_url)
    expect(page.locator("#view [data-retry]")).to_be_visible()
    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator(".dd-empty span")).to_have_text("文章索引讀取失敗")
    expect(page.locator("#qRetry")).to_be_visible()
    page.unroute("**/data/articles.json")
    page.click("#qRetry")
    expect(page.locator(".dd-name")).to_have_text("NGINX")
    trackers[page].errors.clear()  # app.js 以 console.error 記下列表頁的讀取失敗


def test_retry_refetches_malformed_article(
    page: Page, base_url: str, trackers: dict[Page, Tracker]
) -> None:
    page.route("**/data/articles/nginx/nginx.json", lambda r: r.fulfill(json={}), times=1)
    goto(page, base_url + "#/a/nginx/nginx")
    page.click("[data-retry]")
    expect(page.locator(".a-head h1")).to_have_text("NGINX")
    trackers[page].errors.clear()


def test_offline_search_keeps_loaded_index_after_ttl(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.fill("#q", "nginx")
    expect(page.locator(".dd-name")).to_have_text("NGINX")
    page.click("#qClear")
    page.clock.set_fixed_time(NOW + timedelta(minutes=16))
    page.context.set_offline(True)
    page.fill("#q", "superpowers")
    expect(page.locator(".dd-name")).to_have_text("superpowers")


def test_search_refreshes_with_list_after_ttl(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.fill("#q", "nginx")
    expect(page.locator(".dd-name")).to_have_text("NGINX")
    page.click("#qClear")

    def rename(data: Any) -> Any:
        data["items"][0]["title"] = "NewTestArticle"
        return data

    patch_json(page, "articles", rename)
    page.clock.set_fixed_time(NOW + timedelta(minutes=16))
    page.click('[data-sort="stars"]')
    expect(page.locator(".card .name", has_text="NewTestArticle")).to_be_visible()
    page.fill("#q", "NewTestArticle")
    expect(page.locator(".dd-name")).to_have_text("NewTestArticle")


def test_search_index_failure_retries_when_search_box_is_focused_again(
    page: Page, base_url: str, trackers: dict[Page, Tracker]
) -> None:
    fail_data(page)
    goto(page, base_url)
    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator("#qRetry")).to_be_visible()
    page.unroute("**/data/**")
    page.locator("#q").blur()
    page.locator("#q").focus()
    expect(page.locator(".dd-item")).to_have_count(1)
    assert dd_names(page) == ["NGINX"]
    trackers[page].errors.clear()
    trackers[page].failed.clear()


def test_search_shows_first_results_only(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click("#q")
    page.keyboard.type("github")
    expect(page.locator(".dd-item")).to_have_count(8)
    expect(page.locator(".dd-foot")).to_have_text("符合 10 篇，顯示前 8 篇・↑↓ 選擇・Enter 開啟")


def test_search_marks_match_in_original_text(page: Page, base_url: str) -> None:
    """İ 轉成小寫後變成兩個字元，標示位置要以原字串為準。"""

    def dotted(data: Any) -> Any:
        for item in data["items"]:
            if item["repo"] == "nginx/nginx":
                item["title"] = "İİİ NGINX"
        return data

    patch_json(page, "articles", dotted)
    goto(page, base_url)
    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator(".dd-item .dd-name mark")).to_have_text("NGINX")


@pytest.mark.parametrize("key", ["Tab", "Escape"])
def test_search_stays_closed_when_the_index_arrives_later(
    page: Page, base_url: str, key: str
) -> None:
    held: list[Route] = []
    page.route("**/data/search.json", lambda route: held.append(route))
    goto(page, base_url)
    with page.expect_request("**/data/search.json"):
        page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator("#qPanel .dd-empty")).to_have_text("載入文章索引中…")
    if key == "Escape":
        # Chromium 的 Esc 會清空搜尋框；擋下預設動作，模擬 Esc 後保留文字的瀏覽器
        page.evaluate(
            "document.querySelector('#q').addEventListener('keydown',"
            " e => { if (e.key === 'Escape') e.preventDefault(); })"
        )
    page.keyboard.press(key)
    expect(page.locator("#qPanel")).to_be_hidden()
    held[0].fallback()
    page.wait_for_function("idxState === 'ready'")
    next_frames(page)
    expect(page.locator("#qPanel")).to_be_hidden()
    expect(page.locator("#q")).to_have_attribute("aria-expanded", "false")
    expect(page.locator("#live")).not_to_contain_text("符合")
    if key == "Escape":
        page.fill("#q", "nginx")
        expect(page.locator(".dd-item")).to_have_count(1)


@pytest.mark.parametrize("action", ["open", "back", "filter"])
def test_search_keeps_focus_when_the_page_finishes_loading(
    page: Page, base_url: str, action: str
) -> None:
    goto(page, base_url)
    if action == "back":
        page.locator("#listItems .name a").first.click()
        loaded(page)
        expect(page.locator(".a-head h1")).to_be_focused()
    page.evaluate("dataCache.delete('meta')")
    held: list[Route] = []
    page.route("**/data/meta.json", held.append, times=1)
    with page.expect_request("**/data/meta.json"):
        if action == "open":
            page.click('#tabs a[href="#/tags"]')
        elif action == "back":
            page.go_back()
        else:
            page.click('[data-sort="stars"]')
    q, items = page.locator("#q"), page.locator("#qList .dd-item")
    q.fill("e")
    expect(items.first).to_be_visible()
    expect(page.locator("#view")).to_have_attribute("aria-busy", "true")
    held[0].continue_()
    loaded(page)
    next_frames(page)
    expect(q).to_be_focused()
    expect(items.first).to_be_visible()


def test_back_focuses_the_link_when_the_viewport_shrinks(page: Page, base_url: str) -> None:
    page.set_viewport_size({"width": 390, "height": 500})
    goto(page, base_url)
    link = page.locator("#listItems .name a").last
    link.click()
    loaded(page)
    page.set_viewport_size({"width": 390, "height": 150})
    page.go_back()
    expect(link).to_be_focused()
    expect(link).not_to_be_in_viewport()


@pytest.mark.parametrize("action", ["reload", "forward_back"])
def test_link_scrolled_out_of_view_is_not_focused_again(
    page: Page, base_url: str, action: str
) -> None:
    page.set_viewport_size({"width": 390, "height": 500})
    goto(page, base_url)
    link = page.locator("#listItems .name a").last
    link.click()
    loaded(page)
    page.go_back()
    expect(link).to_be_focused()
    expect(link).to_be_in_viewport()
    page.evaluate("window.scrollTo(0, 0)")
    page.click("#themeBtn")
    next_frames(page)
    if action == "reload":
        page.reload()
    else:
        page.go_forward()
        loaded(page)
        page.go_back()
    expect(link).to_be_attached()
    loaded(page)
    next_frames(page)
    expect(link).not_to_be_focused()
    page.keyboard.press("Tab")
    next_frames(page)
    assert page.evaluate("scrollY") == 0


@pytest.mark.parametrize("searching", [True, False])
@pytest.mark.parametrize("action", ["back", "reload"])
def test_scroll_is_restored_unless_searching(
    page: Page, base_url: str, action: str, searching: bool
) -> None:
    page.set_viewport_size({"width": 390, "height": 500})
    goto(page, base_url)
    links = page.locator("#listItems .name a")
    links.last.scroll_into_view_if_needed()
    next_frames(page)
    y = page.evaluate("scrollY")
    assert y > 200
    if action == "back":
        links.last.click()
        loaded(page)
        page.evaluate("dataCache.delete('meta')")
    held: list[Route] = []
    page.route("**/data/meta.json", held.append, times=1)
    with page.expect_request("**/data/meta.json"):
        page.go_back() if action == "back" else page.reload()
    view, q = page.locator("#view"), page.locator("#q")
    expect(view).to_have_attribute("aria-busy", "true")
    if searching:
        page.keyboard.press("/")
        page.keyboard.type("e")
    held[0].continue_()
    expect(view).not_to_have_attribute("aria-busy", "true")
    next_frames(page)
    if searching:
        expect(q).to_be_focused()
        expect(q).to_be_in_viewport()
    else:
        assert page.evaluate("scrollY") == pytest.approx(y, abs=2)


def test_search_closes_when_focus_leaves(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click("#q")
    page.keyboard.type("nginx")
    expect(page.locator("#qPanel")).to_be_visible()
    page.keyboard.press("Tab")
    expect(page.locator("#themeBtn")).to_be_focused()
    expect(page.locator("#qPanel")).to_be_hidden()
    expect(page.locator("#q")).to_have_attribute("aria-expanded", "false")


def next_day(page: Page) -> None:
    """瀏覽器時鐘跨過 UTC 日期後，分頁回到前景。"""
    page.clock.set_fixed_time(NOW + timedelta(days=1))
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


def test_search_reloads_data_after_the_day_changes(page: Page, base_url: str) -> None:
    goto(page, base_url)
    q = page.locator("#q")
    first = page.locator(".dd-item a.dd-link").first
    q.fill("nginx")
    expect(first).to_have_attribute("href", "#/a/nginx/nginx")
    requests: list[str] = []
    page.on("request", lambda r: requests.append(r.url))
    next_day(page)
    q.fill("ngin")
    expect(first).to_have_attribute("href", "#/a/nginx/nginx")
    assert any(u.endswith("/data/articles.json") for u in requests), requests
    assert any(u.endswith("/data/search.json") for u in requests), requests


@pytest.mark.parametrize("failed", [False, True])
def test_search_ignores_the_index_requested_before_the_day_changed(
    page: Page, base_url: str, trackers: dict[Page, Tracker], failed: bool
) -> None:
    held: list[Route] = []
    page.route("**/data/search.json", held.append, times=1)
    goto(page, base_url)
    q, items = page.locator("#q"), page.locator("#qList .dd-item")
    with page.expect_request("**/data/search.json"):
        q.fill("e")
    next_day(page)
    # 不再輸入也要看到重新載入的結果。
    expect(items.nth(1)).to_be_visible()
    q.press("ArrowDown")
    with page.expect_event("requestfailed" if failed else "requestfinished"):
        held[0].abort() if failed else held[0].continue_()
    next_frames(page)
    expect(items.nth(1)).to_have_attribute("aria-selected", "true")
    assert page.evaluate("dataCache.has('search')")
    if failed:
        trackers[page].failed.clear()


@pytest.mark.parametrize("name", ["meta", "articles", "tags"])
def test_search_keeps_selection_when_a_page_requested_before_the_day_changed_loads(
    page: Page, base_url: str, name: str
) -> None:
    held: list[Route] = []
    page.route(f"**/data/{name}.json", held.append, times=1)
    with page.expect_request(f"**/data/{name}.json"):
        page.goto(base_url)
    next_day(page)
    q, items = page.locator("#q"), page.locator("#qList .dd-item")
    q.fill("e")
    expect(items.nth(1)).to_be_visible()
    q.press("ArrowDown")
    href = items.nth(1).locator("a").get_attribute("href")
    expect(page.locator("#view")).to_have_attribute("aria-busy", "true")
    held[0].continue_()
    loaded(page)
    next_frames(page)
    expect(items.nth(1)).to_have_attribute("aria-selected", "true")
    q.press("Enter")
    expect(page).to_have_url(f"{base_url}{href}")


def test_loading_more_works_after_the_day_changes(page: Page, base_url: str) -> None:
    open_many(page, base_url)
    expect_cards(page, 24)
    next_day(page)
    scroll_to_more(page)
    expect_cards(page, 48)


@pytest.mark.parametrize(
    ("focus", "expected"),
    [
        ('[data-sort="stars"]', '[data-sort="stars"]'),
        ('[data-repo="obra/superpowers"] .name a', '[data-repo="obra/superpowers"] .name a'),
        ('[data-repo="HKUDS/CLI-Anything"] .name a', '[data-tagpanel="toggle"]'),
    ],
)
def test_recent_filter_refreshes_at_local_midnight(
    page: Page, base_url: str, focus: str, expected: str
) -> None:
    # CLI-Anything 在 10/28 發現，11/27 起不再列入近 30 天。
    midnight = (NOW + timedelta(days=2)).replace(hour=0)
    page.clock.set_fixed_time(midnight - timedelta(minutes=1))
    goto(page, base_url + "#/?recent=30&sort=stars")
    expect_cards(page, 8)
    page.focus(focus)
    page.clock.set_fixed_time(midnight)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    expect_cards(page, 7)
    assert kpi_values(page)[2] == "7"
    expect(page.locator('[data-sort="stars"]')).to_have_attribute("aria-pressed", "true")
    expect(page.locator(expected)).to_be_focused()


def test_recent_count_keeps_focus_on_day_change(page: Page, base_url: str) -> None:
    goto(page, base_url)
    link = page.locator("[data-recent] a")
    link.focus()
    page.clock.set_fixed_time(NOW + timedelta(days=2))
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    expect(link).to_contain_text("7")
    expect(link).to_be_focused()


def test_day_change_after_list_render_error(
    page: Page, base_url: str, trackers: dict[Page, Tracker]
) -> None:
    def malformed(data: Any) -> Any:
        data["items"][0]["tags"] = None
        return data

    patch_json(page, "articles", malformed)
    goto(page, base_url)
    expect(page.locator("[data-retry]")).to_be_visible()
    trackers[page].errors.clear()  # 頁面已記錄文章格式錯誤
    next_day(page)
    expect(page.locator("[data-retry]")).to_be_visible()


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
    expect(page.locator(".sk-card").first).to_be_attached()


def test_state_error(page: Page, base_url: str, trackers: dict[Page, Tracker]) -> None:
    fail_data(page)
    page.goto(base_url + "#/")
    expect(page.locator("#view")).to_contain_text("資料讀取失敗")
    trackers[page].errors.clear()  # app.js 以 console.error 記下讀取失敗
    trackers[page].failed.clear()


# ---------------------------------------------------------------- 英文介面

EN_CASES = [
    ("#/", "normal"),
    ("#/", "list-view"),
    ("#/", "more"),
    ("#/", "empty"),
    ("#/", "error"),
    ("#/", "search-results"),
    ("#/", "search-none"),
    ("#/", "search-failed"),
    ("#/", "search-text-failed"),
    ("#/?tags=ai&rating=rec", "normal"),
    ("#/tags", "normal"),
    ("#/a/nginx/nginx", "normal"),
    ("#/a/example-org/legacy-sync", "normal"),
    ("#/a/no/such", "normal"),
]


def search_for(page: Page, text: str) -> None:
    page.click("#q")
    page.keyboard.type(text)
    expect(page.locator("#qPanel .dd-item, #qPanel .dd-empty").first).to_be_visible()
    expect(page.locator("#qPanel")).not_to_contain_text("Loading")


@pytest.mark.parametrize(("route", "state"), EN_CASES)
def test_english_has_no_chinese(
    page: Page, server_url: str, trackers: dict[Page, Tracker], route: str, state: str
) -> None:
    site = "empty-en" if state == "empty" else "en"
    if state in ("error", "search-failed"):
        fail_data(page)
    elif state == "search-text-failed":
        page.route("**/data/search.json", lambda route: route.abort())
    elif state == "list-view":
        page.add_init_script(LIST_VIEW)
    if state == "more":
        open_many(page, f"{server_url}{site}/")
        expect(page.locator("#moreBtn")).to_have_text("Show more (36 left)")
    else:
        goto(page, f"{server_url}{site}/{route}")
    if state in ("normal", "list-view") and route == "#/":
        page.click('[data-tagpanel="toggle"]')
        expect(page.locator("#tagPanel")).to_be_visible()
    if state == "search-results":
        search_for(page, "ai")
        expect(page.locator(".dd-foot")).to_be_visible()
    elif state == "search-none":
        search_for(page, "zzzz")
    elif state == "search-failed":
        search_for(page, "nginx")
        expect(page.locator("#qRetry")).to_be_visible()
    elif state == "search-text-failed":
        search_for(page, "nginx")
        expect(page.locator(".dd-note #qRetry")).to_be_visible()
    bad = sorted(set(CJK.findall(page.evaluate(NO_CJK_JS))))
    assert not bad, f"英文版殘留中文 {route} {state}: {''.join(bad)[:40]}"
    if state in ("error", "search-failed"):
        trackers[page].errors.clear()
    if state in ("error", "search-failed", "search-text-failed"):
        trackers[page].failed.clear()


@pytest.mark.parametrize("view", ["cards", "list"])
def test_english_star_count_is_singular_for_one(page: Page, base_url_en: str, view: str) -> None:
    def one_star(data: Any) -> Any:
        data["items"][0]["repo_meta"]["stars"] = 1
        return data

    patch_json(page, "articles", one_star)
    if view == "list":
        page.add_init_script(LIST_VIEW)
    goto(page, base_url_en)
    first = page.locator("#listItems > li").first
    expect(first.locator(".stars:visible .sr")).to_have_text("1 star")
    expect(page.locator("#listItems > li").nth(1).locator(".stars:visible .sr")).to_have_text(
        re.compile(r"^[\d,]+ stars$")
    )


# ---------------------------------------------------------------- 寬度


@pytest.mark.parametrize(
    ("route", "view"),
    [
        ("#/", "cards"),
        ("#/", "list"),
        ("#/?tags=ai,python&rating=rec", "cards"),
        ("#/?tags=ai,python&rating=rec", "list"),
        ("#/tags", "cards"),
        ("#/a/firecrawl/firecrawl", "cards"),
    ],
)
@pytest.mark.parametrize("width", [360, 390, 768, 1100, 1440, 2560])
@pytest.mark.parametrize("site", ["zh", "en"])
def test_no_horizontal_scroll(
    open_page: OpenPage, server_url: str, site: str, width: int, route: str, view: str
) -> None:
    page = open_page(width, 800)
    if view == "list":
        page.add_init_script(LIST_VIEW)
    goto(page, f"{server_url}{site}/{route}")
    if route.startswith("#/?") or route == "#/":
        page.click('[data-tagpanel="toggle"]')
        expect(page.locator("#tagPanel")).to_be_visible()
    for scheme in ("light", "dark"):
        page.emulate_media(color_scheme=scheme)
        sw = page.evaluate("document.documentElement.scrollWidth")
        assert sw <= width, f"{width}px 無橫向捲動 {site} {route} {view} {scheme} {sw}"


@pytest.mark.parametrize("site", ["zh", "en"])
def test_long_back_label_fits_360px(open_page: OpenPage, server_url: str, site: str) -> None:
    page = open_page(360, 800)
    goto(page, f"{server_url}{site}/#/?tags=ai,python&rating=watch")
    page.locator("#view .card .name a").first.click()
    expect(page.locator(".a-head h1")).to_be_visible()
    sw = page.evaluate("document.documentElement.scrollWidth")
    assert sw <= 360, f"返回按鈕的文字含篩選條件時不超出版面 {site} {sw}"


ARTICLE_BOXES_JS = """() => Object.fromEntries(
  ['.wrap', '.a-page .back', '.a-head', '.a-side', '.a-toc', '.md'].map(s => {
    const r = document.querySelector(s).getBoundingClientRect();
    const pad = s === '.wrap' ? parseFloat(getComputedStyle(document.querySelector(s)).paddingLeft)
      : 0;
    return [s, { x: r.left + pad, y: r.top + scrollY, w: r.width - 2 * pad, h: r.height }];
  }))"""


@pytest.mark.parametrize("width", [1440, 2560])
def test_article_page_has_three_columns_on_wide_screens(
    open_page: OpenPage, server_url: str, width: int
) -> None:
    page = open_page(width, 800)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")
    expect(page.locator(".a-head h1")).to_be_visible()
    b = page.evaluate(ARTICLE_BOXES_JS)
    wrap, toc, head, side, body = b[".wrap"], b[".a-toc"], b[".a-head"], b[".a-side"], b[".md"]
    assert abs(toc["x"] - wrap["x"]) < 1, "目錄貼齊內容區左緣"
    assert abs(b[".a-page .back"]["x"] - wrap["x"]) < 1, "返回按鈕貼齊內容區左緣"
    assert abs(side["x"] + side["w"] - (wrap["x"] + wrap["w"])) < 1, "repo 資訊貼齊內容區右緣"
    assert toc["w"] == 220 and side["w"] == 300, "目錄 220px、repo 資訊 300px"
    assert toc["x"] + toc["w"] < head["x"] and head["x"] + head["w"] < side["x"], "三欄"
    assert abs(body["x"] - head["x"]) < 1 and body["y"] > head["y"] + head["h"], "內文在標頭卡下方"
    p = page.locator(".md > p").first.bounding_box()
    table = page.locator(".md .md-table-wrap").first.bounding_box()
    assert p and table
    assert abs(p["width"] - table["width"]) < 1, "中文段落和表格一樣填滿內文卡"


def test_article_page_moves_toc_under_repo_info(open_page: OpenPage, server_url: str) -> None:
    page = open_page(1200, 800)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")
    expect(page.locator(".a-head h1")).to_be_visible()
    b = page.evaluate(ARTICLE_BOXES_JS)
    head, side, toc, body = b[".a-head"], b[".a-side"], b[".a-toc"], b[".md"]
    assert abs(toc["x"] - side["x"]) < 1 and toc["y"] >= side["y"] + side["h"], (
        "目錄在 repo 資訊下方"
    )
    assert abs(body["x"] - head["x"]) < 1 and body["x"] + body["w"] < side["x"], "兩欄"


@pytest.mark.parametrize(("width", "side_by_side"), [(1000, True), (390, False)])
def test_article_page_single_column(
    open_page: OpenPage, server_url: str, width: int, side_by_side: bool
) -> None:
    page = open_page(width, 800)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")
    expect(page.locator(".a-head h1")).to_be_visible()
    b = page.evaluate(ARTICLE_BOXES_JS)
    head, side, toc, body = b[".a-head"], b[".a-side"], b[".a-toc"], b[".md"]
    assert side["y"] >= head["y"] + head["h"], "repo 資訊在標頭卡之後"
    if side_by_side:
        assert abs(toc["y"] - side["y"]) < 1 and toc["x"] > side["x"], "repo 資訊與目錄並排"
    else:
        assert toc["y"] >= side["y"] + side["h"], "720px 以下上下排"
    assert body["y"] >= max(side["y"] + side["h"], toc["y"] + toc["h"]), "內文在最後"
    assert abs(body["w"] - head["w"]) < 1, "內文填滿單欄"


def test_mini_bar_appears_after_the_title_scrolls_away(
    open_page: OpenPage, server_url: str
) -> None:
    page = open_page(1440, 700)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")
    expect(page.locator(".a-head h1")).to_be_visible()
    mini = page.locator(".a-mini")
    expect(mini).to_be_hidden()
    page.evaluate("window.scrollTo(0, 400)")
    expect(mini).to_be_visible()
    expect(mini.locator(".a-mini-title")).to_have_text("NGINX")
    tabs = page.locator("#subnav").bounding_box()
    bar = mini.bounding_box()
    side = page.locator(".a-side").bounding_box()
    assert tabs and bar and side
    assert tabs["y"] + tabs["height"] <= 0, "文章頁的分頁列跟著捲走"
    assert bar["y"] == 0, "固定列貼齊視窗頂端"
    assert bar["height"] <= 60, "固定列只佔一行"
    assert side["y"] >= bar["y"] + bar["height"], "右欄不被固定列蓋住"
    page.evaluate("window.scrollTo(0, 0)")
    expect(mini).to_be_hidden()
    page.evaluate("window.scrollTo(0, 400)")
    mini.locator(".a-mini-back").click()
    expect(page.locator("#view .card")).not_to_have_count(0)


def test_mini_bar_is_not_used_on_narrow_screens(open_page: OpenPage, server_url: str) -> None:
    page = open_page(390, 800)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")
    page.evaluate("window.scrollTo(0, 600)")
    page.wait_for_function("window.scrollY === 600")
    expect(page.locator(".a-mini")).to_be_hidden()


@pytest.mark.parametrize("route", ["#/", "#/tags", "#/a/nginx/nginx"])
def test_content_width_is_capped_and_centered(
    open_page: OpenPage, server_url: str, route: str
) -> None:
    page = open_page(2560, 900)
    goto(page, f"{server_url}zh/{route}")
    loaded(page)
    view = page.evaluate("document.documentElement.clientWidth")
    for sel in (".hdr-in", ".wrap", ".foot-in"):
        box = page.locator(sel).bounding_box()
        assert box is not None and box["width"] == 1680, f"{sel} 最寬 1680px"
        assert abs(box["x"] - (view - box["x"] - box["width"])) <= 1, f"{sel} 置中"


HEAD_SIDE_PADDING_JS = """() => ['.head', '#filters', '.head-tail'].map(s => {
  const c = getComputedStyle(document.querySelector(s));
  return [c.paddingLeft, c.paddingRight];
})"""


@pytest.mark.parametrize(
    ("width", "side", "head_bottom"), [(390, "16px", "4px"), (1440, "24px", "8px")]
)
def test_head_card_sections_share_side_padding(
    open_page: OpenPage, base_url: str, width: int, side: str, head_bottom: str
) -> None:
    page = open_page(width, 800)
    goto(page, base_url)
    assert page.evaluate(HEAD_SIDE_PADDING_JS) == [[side, side]] * 3
    expect(page.locator(".head")).to_have_css("padding-bottom", head_bottom)


@pytest.mark.parametrize("width", [360, 390])
@pytest.mark.parametrize("site", ["zh", "en"])
def test_segmented_buttons_are_fully_visible_on_phones(
    open_page: OpenPage, server_url: str, site: str, width: int
) -> None:
    page = open_page(width, 800)
    goto(page, f"{server_url}{site}/#/")
    page.click("[data-viewopts]")
    for seg in page.locator("#filters .seg").all():
        box = seg.bounding_box()
        assert box is not None
        assert seg.evaluate("e => e.scrollWidth <= e.clientWidth"), "按鈕列不需要橫向捲動"
        for button in seg.locator("button").all():
            b = button.bounding_box()
            assert (
                b is not None
                and b["x"] >= box["x"]
                and b["x"] + b["width"] <= box["x"] + box["width"] + 0.5
            ), f"{button.inner_text()} 完整顯示"


@pytest.mark.parametrize(
    ("index", "hash", "count"),
    [(0, "#/", 10), (1, "#/?rating=must", 2), (2, "#/?recent=30", 8), (3, "#/?archived=1", 1)],
)
def test_kpi_numbers_open_filtered_lists(
    page: Page, base_url: str, index: int, hash: str, count: int
) -> None:
    goto(page, base_url + "#/?tags=python&sort=stars")
    page.locator(".kpi .kpi-link").nth(index).click()
    page.wait_for_function(f"location.hash === {hash!r}")
    loaded(page)
    expect_cards(page, count)
    page.go_back()
    page.wait_for_function("location.hash === '#/?tags=python&sort=stars'")


def test_recent_and_archived_filters(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?recent=30&tags=ai")
    expect_cards(page, 6)
    expect(page.locator(".summary-line")).to_have_text("近 30 天・ai・共 6 篇・依發現日期由新到舊")
    expect(page.locator('[data-cond="recent"]')).to_have_attribute(
        "aria-label", "移除條件：近 30 天"
    )
    page.click('[data-rating="rec"]')
    page.wait_for_function("location.hash === '#/?tags=ai&rating=rec&recent=30'")
    expect_cards(page, 2)
    page.click('[data-cond="recent"]')
    page.wait_for_function("location.hash === '#/?tags=ai&rating=rec'")
    expect_cards(page, 2)
    goto(page, base_url + "#/?archived=1")
    expect(page.locator("#view .card .name")).to_have_text(["legacy-sync（示意：已封存）"])
    page.locator("#view .card .name a").click()
    expect(page.locator(".back")).to_have_text("返回收藏文章（已封存）")
    page.click(".back")
    page.wait_for_function("location.hash === '#/?archived=1'")
    page.click("[data-clear]")
    page.wait_for_function("location.hash === '#/'")
    expect_cards(page, 10)


def test_tag_panel_counts_respect_recent_filter(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?recent=30")
    page.click('[data-tagpanel="toggle"]')
    expect(page.locator('#tagPanel [data-tag="ai"] .n')).to_have_text("6")
    expect(page.locator('#tagPanel [data-tag="golang"]')).to_be_disabled()


def test_top_rating_follows_the_vocabulary(page: Page, base_url: str) -> None:
    """tags.toml 把最高一級改名：數字列、連結與徽章樣式都跟著變。"""

    def vocabulary(data: Any) -> Any:
        data["ratings"][0] |= {"key": "top", "label": "首選"}
        return data

    def counts(data: Any) -> Any:
        data["ratings"]["top"] = data["ratings"].pop("must")
        return data

    def articles(data: Any) -> Any:
        for item in data["items"]:
            item["rating"] = "top" if item["rating"] == "must" else item["rating"]
        return data

    patch_json(page, "tags", vocabulary)
    patch_json(page, "meta", counts)
    patch_json(page, "articles", articles)
    goto(page, base_url)
    expect(page.locator(".kpi dt").nth(1)).to_have_text("首選")
    link = page.locator(".kpi .kpi-link").nth(1)
    expect(link).to_have_text("2（列出首選的文章）")
    link.click()
    page.wait_for_function("location.hash === '#/?rating=top'")
    expect_cards(page, 2)
    badge = page.locator("#view .card .rating").first
    expect(badge).to_contain_text("首選")
    expect(badge).to_have_css("background-color", "rgb(180, 83, 9)")


def test_kpi_zero_is_not_a_link(page: Page, server_url: str) -> None:
    goto(page, server_url + "empty-zh/#/")
    expect(page.locator(".kpi dd")).to_have_count(4)
    expect(page.locator(".kpi .kpi-link")).to_have_count(0)


# ---------------------------------------------------------------- 長清單分批載入


def many_articles(n: int) -> Callable[[Any], Any]:
    """在示意文章後面接上日期較舊的複本，湊滿 n 篇。"""

    def change(data: Any) -> Any:
        extra = []
        for i in range(n - len(data["items"])):
            a = dict(data["items"][i % len(data["items"])])
            a["repo"] = f"copy/item-{i:03d}"
            a["title"] = f"Copy {i:03d}"
            a["discovered"] = f"2025-01-{1 + i % 28:02d}"
            extra.append(a)
        return {"items": data["items"] + extra}

    return change


def open_many(page: Page, base_url: str, n: int = 60) -> None:
    patch_json(page, "articles", many_articles(n))
    page.route(
        "**/data/articles/copy/*.json",
        lambda r: r.fulfill(json={"repo": "copy", "html": "<p>copy</p>", "toc": []}),
    )
    goto(page, base_url + "#/")


def scroll_to_more(page: Page) -> None:
    page.locator("#listMore").scroll_into_view_if_needed()


def scroll_to_bottom(page: Page) -> None:
    """捲到頁底，等到自動載入對這個位置的判斷已經執行。"""
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_function("innerHeight + scrollY >= document.documentElement.scrollHeight - 1")
    next_frames(page)


def test_list_loads_more_when_scrolled(page: Page, base_url: str) -> None:
    open_many(page, base_url)
    expect_cards(page, 24)
    expect(page.locator("#listMore .list-status")).to_have_text("已顯示 24 / 60 篇")
    expect(page.locator("#moreBtn")).to_have_text("顯示更多（還有 36 篇）")
    scroll_to_more(page)
    expect_cards(page, 48)
    scroll_to_more(page)
    expect_cards(page, 60)
    expect(page.locator("#listMore .list-status")).to_have_text("已顯示全部 60 篇")
    expect(page.locator("#moreBtn")).to_have_count(0)
    expect(page.locator("#live")).to_have_text("已顯示全部 60 篇")


def test_auto_loading_stops_so_the_footer_is_reachable(page: Page, base_url: str) -> None:
    open_many(page, base_url, 150)
    for n in (48, 72, 96):
        scroll_to_more(page)
        expect_cards(page, n)
    scroll_to_bottom(page)
    expect_cards(page, 96)
    expect(page.locator(".foot")).to_be_in_viewport()
    page.click("#moreBtn")
    expect_cards(page, 120)


def test_more_button_moves_focus_to_the_first_new_card(page: Page, base_url: str) -> None:
    page.add_init_script("delete window.IntersectionObserver")
    open_many(page, base_url)
    expect_cards(page, 24)
    page.focus("#moreBtn")
    page.keyboard.press("Enter")
    expect_cards(page, 48)
    expect(page.locator("#view .card .name a").nth(24)).to_be_focused()
    expect(page.locator("#live")).to_have_text("已顯示 48 / 60 篇")


def test_loading_more_keeps_focus(page: Page, base_url: str) -> None:
    open_many(page, base_url)
    last = page.locator("#view .card .name a").nth(23)
    # 取得焦點時捲動到最後一張卡片，已進入自動載入的範圍，再捲動會多載一批。
    last.focus()
    expect_cards(page, 48)
    expect(last).to_be_focused()


def test_auto_loading_continues_while_the_button_stays_in_range(
    open_page: OpenPage, base_url: str
) -> None:
    """視窗很高時，接上一批後按鈕仍在判定範圍內，要重新觀察才會再接下一批。"""
    page = open_page(1440, 3000)
    open_many(page, base_url)
    scroll_to_more(page)
    expect_cards(page, 60)


def test_removing_a_tag_from_an_unrendered_card_moves_focus_to_the_tag_button(
    page: Page, base_url: str
) -> None:
    open_many(page, base_url)
    goto(page, base_url + "#/?tags=cpp")
    expect_cards(page, 6)
    page.locator('#view .card [data-tag="cpp"]').last.click()
    page.wait_for_function("location.hash === '#/'")
    expect_cards(page, 24)
    expect(page.locator('[data-tagpanel="toggle"]')).to_be_focused()


def test_auto_loading_cap_counts_batches_of_the_current_view(page: Page, base_url: str) -> None:
    """卡片檢視載入 72 篇後改成列表檢視並重新整理：還原 72 列，自動載入只補到 192 列。"""
    open_many(page, base_url, 250)
    for n in (48, 72):
        scroll_to_more(page)
        expect_cards(page, n)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_function("window.scrollY === 0")
    page.add_init_script(LIST_VIEW)
    page.reload()
    loaded(page)
    expect_rows(page, 72)
    for n in (120, 168, 192):
        scroll_to_more(page)
        expect_rows(page, n)
    scroll_to_bottom(page)
    expect_rows(page, 192)
    expect(page.locator("#listMore .list-status")).to_have_text("已顯示 192 / 250 篇")


def test_filter_change_starts_from_the_first_batch(page: Page, base_url: str) -> None:
    open_many(page, base_url)
    scroll_to_more(page)
    expect_cards(page, 48)
    page.evaluate("window.scrollTo(0, 0)")
    page.click('[data-sort="rating"]')
    page.wait_for_function("location.hash === '#/?sort=rating'")
    expect_cards(page, 24)


def test_back_restores_loaded_cards_and_scroll(page: Page, base_url: str) -> None:
    open_many(page, base_url)
    scroll_to_more(page)
    expect_cards(page, 48)
    # 選第 2 批前段的卡片：返回後它離清單底部夠遠，不會立刻再載入下一批
    target = page.locator("#view .card .name a").nth(26)
    target.scroll_into_view_if_needed()
    y = page.evaluate("window.scrollY")
    target.click()
    page.wait_for_function("location.hash.startsWith('#/a/')")
    page.go_back()
    page.wait_for_function("location.hash === '#/'")
    expect_cards(page, 48)
    page.wait_for_function(f"Math.abs(window.scrollY - {y}) <= 2")
    expect(page.locator("#view .card .name a").nth(26)).to_be_focused()


def test_short_lists_have_no_more_section(page: Page, base_url: str) -> None:
    goto(page, base_url)
    expect_cards(page, 10)
    expect(page.locator("#listMore")).to_have_count(0)


# ---------------------------------------------------------------- 列表檢視


def expect_rows(page: Page, n: int) -> None:
    expect(page.locator("#view ol.rows > li")).to_have_count(n)


def test_list_view_toggle_is_remembered(page: Page, base_url: str) -> None:
    goto(page, base_url)
    expect(page.locator('[data-view="cards"]')).to_have_attribute("aria-pressed", "true")
    page.click('[data-view="list"]')
    expect_rows(page, 10)
    expect(page.locator('[data-view="list"]')).to_be_focused()
    expect(page.locator('[data-view="list"]')).to_have_attribute("aria-pressed", "true")
    assert page.evaluate("location.hash") == "#/", "檢視方式不寫進網址"
    assert page.evaluate("localStorage.getItem('starcore-view')") == "list"
    page.reload()
    loaded(page)
    expect_rows(page, 10)
    expect(page.locator('[data-view="list"]')).to_have_attribute("aria-pressed", "true")
    row = page.locator('.row[data-repo="nginx/nginx"]')
    expect(row.locator(".name a")).to_have_text("NGINX")
    expect(row.locator(".repo-name")).to_have_text("nginx/nginx")
    expect(row.locator(".rating")).to_contain_text("必備")
    expect(row.locator(".tags .tag")).to_have_count(2)
    expect(row.locator(".r-date")).to_contain_text("2026-")
    goto(page, base_url + "#/?sort=rating")
    expect_rows(page, 10)
    page.click('[data-view="cards"]')
    expect_cards(page, 10)
    goto(page, base_url)
    expect_cards(page, 10)


FILTERS_STUCK_JS = """() => {
  const f = document.querySelector('#filters');
  return Math.abs(f.getBoundingClientRect().top - parseFloat(getComputedStyle(f).top)) < 1
    && Math.abs(document.querySelector('.summary-line').getBoundingClientRect().top
      - f.getBoundingClientRect().bottom) < 20;
}"""


@pytest.mark.parametrize(
    ("start", "loaded_n", "switch_to", "first_batch", "status"),
    [
        ("cards", 48, "list", 48, "已顯示 48 / 60 篇"),
        ("list", 60, "cards", 24, "已顯示 24 / 60 篇"),
    ],
)
def test_switching_view_starts_from_the_first_batch_at_the_list_top(
    open_page: OpenPage,
    base_url: str,
    start: str,
    loaded_n: int,
    switch_to: str,
    first_batch: int,
    status: str,
) -> None:
    page = open_page(1440, 700)
    if start == "list":
        page.add_init_script(LIST_VIEW)
    open_many(page, base_url)
    items = page.locator("#listItems > li")
    scroll_to_more(page)
    expect(items).to_have_count(loaded_n)
    button = page.locator(f'[data-view="{switch_to}"]')
    button.click()
    expect(items).to_have_count(first_batch)
    expect(page.locator("#listMore .list-status")).to_have_text(status)
    expect(button).to_be_focused()
    assert page.evaluate(FILTERS_STUCK_JS), "捲回清單開頭，篩選列停在吸頂的位置"
    next_frames(page)
    expect(items).to_have_count(first_batch)


def test_list_view_loads_twice_as_many_per_batch(page: Page, base_url: str) -> None:
    page.add_init_script(LIST_VIEW)
    open_many(page, base_url, 250)
    expect_rows(page, 48)
    expect(page.locator("#listMore .list-status")).to_have_text("已顯示 48 / 250 篇")
    for n in (96, 144, 192):
        scroll_to_more(page)
        expect_rows(page, n)
    scroll_to_bottom(page)
    expect_rows(page, 192)
    page.click("#moreBtn")
    expect_rows(page, 240)
    expect(page.locator("#view .row .name a").nth(192)).to_be_focused()


def test_list_view_row_tag_filters(page: Page, base_url: str) -> None:
    page.add_init_script(LIST_VIEW)
    goto(page, base_url)
    tag = page.locator('.row[data-repo="nginx/nginx"] [data-tag="cpp"]')
    tag.click()
    page.wait_for_function("location.hash === '#/?tags=cpp'")
    expect_rows(page, 1)
    expect(page.locator('.row[data-repo="nginx/nginx"] [data-tag="cpp"]')).to_be_focused()


def test_list_view_back_restores_rows(page: Page, base_url: str) -> None:
    page.add_init_script(LIST_VIEW)
    open_many(page, base_url)
    scroll_to_more(page)
    expect_rows(page, 60)
    target = page.locator("#view .row .name a").nth(50)
    target.scroll_into_view_if_needed()
    y = page.evaluate("window.scrollY")
    assert y > 0
    target.click()
    page.wait_for_function("location.hash.startsWith('#/a/')")
    page.go_back()
    page.wait_for_function("location.hash === '#/'")
    expect_rows(page, 60)
    page.wait_for_function(f"Math.abs(window.scrollY - {y}) <= 2")
    expect(page.locator("#view .row .name a").nth(50)).to_be_focused()


# 每列看得到的格子（含超出格子的內容）互不重疊、標籤沒有被截斷，並回傳最窄的摘要寬度
ROW_LAYOUT_JS = """() => {
  const extent = el => {
    let l = Infinity, r = -Infinity, t = Infinity, b = -Infinity;
    for (const e of [el, ...el.querySelectorAll('*')]) {
      if (e.closest('.sr') || !e.checkVisibility()) continue;
      const q = e.getBoundingClientRect();
      if (!q.width || !q.height) continue;
      l = Math.min(l, q.left); r = Math.max(r, q.right);
      t = Math.min(t, q.top); b = Math.max(b, q.bottom);
    }
    return { l, r, t, b };
  };
  const bad = [];
  let minSum = Infinity;
  document.querySelectorAll('#view .row').forEach(row => {
    const cells = [...row.children].filter(c => c.checkVisibility())
      .map(c => [c.className, extent(c)]);
    cells.forEach(([a, A], i) => cells.slice(i + 1).forEach(([b, B]) => {
      if (A.l < B.r - 0.5 && B.l < A.r - 0.5 && A.t < B.b - 0.5 && B.t < A.b - 0.5)
        bad.push(`${row.dataset.repo} ${a}／${b}`);
    }));
    const tags = row.querySelector('.tags');
    if (tags.checkVisibility() && tags.scrollWidth > tags.clientWidth + 1)
      bad.push(`${row.dataset.repo} 標籤被截斷`);
    minSum = Math.min(minSum, row.querySelector('.sum').getBoundingClientRect().width);
  });
  return { bad, minSum };
}"""


@pytest.mark.parametrize("width", [390, 721, 768, 1000, 1100, 1101, 1280, 1281, 1440])
@pytest.mark.parametrize("site", ["zh", "en"])
def test_list_view_columns_fit(open_page: OpenPage, server_url: str, site: str, width: int) -> None:
    page = open_page(width, 800)
    page.add_init_script(LIST_VIEW)
    goto(page, f"{server_url}{site}/#/")
    expect_rows(page, 10)
    result = page.evaluate(ROW_LAYOUT_JS)
    assert result["bad"] == [], f"列表檢視的格子重疊 {site} {width}"
    assert result["minSum"] >= 200, f"摘要寬度 {result['minSum']} {site} {width}"
    assert page.evaluate("document.documentElement.scrollWidth") <= width, "沒有橫向捲軸"
    tags_shown = page.locator("#view .row .tags").first.is_visible()
    assert tags_shown == (width > 1280), "1280px 以下不顯示標籤"


def test_list_view_hover_and_focus_stay_inside_the_rounded_frame(page: Page, base_url: str) -> None:
    page.add_init_script(LIST_VIEW)
    goto(page, base_url)
    assert page.evaluate("getComputedStyle(document.querySelector('.rows')).overflow") == "hidden"
    page.locator("#view .row .name a").first.focus()
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Tab")
    row = page.locator("#view .row").first
    expect(row).to_have_css("outline-style", "solid")
    width = float(row.evaluate("e => parseFloat(getComputedStyle(e).outlineWidth)"))
    offset = float(row.evaluate("e => parseFloat(getComputedStyle(e).outlineOffset)"))
    assert width > 0 and offset <= -width, "焦點外框畫在列的範圍內，不被 .rows 裁掉"


def test_list_view_on_phone(open_page: OpenPage, base_url: str) -> None:
    page = open_page(390, 800)
    page.add_init_script(LIST_VIEW)
    goto(page, base_url)
    row = page.locator('.row[data-repo="nginx/nginx"]')
    expect(row.locator(".name a")).to_be_visible()
    expect(row.locator(".rating")).to_be_visible()
    expect(row.locator(".sum")).to_be_visible()
    for hidden in (".tags", ".r-stars", ".r-date"):
        expect(row.locator(hidden)).to_be_hidden()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "不出現水平捲動"


# ---------------------------------------------------------------- 資料跳脫

XSS = '"><img src=x onerror=window.__x=1>'


def test_article_data_is_escaped_everywhere(page: Page, base_url: str) -> None:
    def articles(data: Any) -> Any:
        for item in data["items"]:
            item["title"] += XSS
            item["summary"] += XSS
        return data

    def search(data: Any) -> Any:
        for item in data["items"]:
            item["text"] = "playwright " + XSS + item["text"]
        return data

    patch_json(page, "articles", articles)
    patch_json(page, "search", search)
    injected = page.locator("#view img, #qPanel img")
    goto(page, base_url)
    expect_cards(page, 10)
    expect(injected).to_have_count(0)
    page.click('[data-view="list"]')
    expect_rows(page, 10)
    expect(page.locator("#view .row .name").first).to_contain_text(XSS)
    expect(injected).to_have_count(0)
    page.click("#q")
    page.keyboard.type("onerror")
    expect(page.locator(".dd-item")).to_have_count(8)
    expect(injected).to_have_count(0)
    page.fill("#q", "playwright")
    expect(page.locator(".dd-snip").first).to_contain_text(XSS)
    expect(injected).to_have_count(0)
    page.fill("#q", "")
    goto(page, base_url + "#/a/obra/superpowers")
    page.locator(".related .card .name a").first.click()
    expect(page.locator(".back")).to_contain_text(XSS)
    expect(page.locator(".a-mini-back")).to_contain_text(XSS)
    expect(injected).to_have_count(0)
    assert page.evaluate("window.__x") is None


# ---------------------------------------------------------------- 頁尾


@pytest.mark.parametrize(
    ("site", "texts"),
    [
        (
            "zh",
            [
                "starstrata 每日趨勢（另開分頁）",
                "starcore 項目收藏",
                "starfault CVE 警示（另開分頁）",
            ],
        ),
        (
            "en",
            [
                "starstrata daily trends (opens in a new tab)",
                "starcore project picks",
                "starfault CVE alerts (opens in a new tab)",
            ],
        ),
    ],
)
def test_footer_lists_the_family_and_the_source(
    page: Page, server_url: str, site: str, texts: list[str]
) -> None:
    goto(page, f"{server_url}{site}/#/")
    items = page.locator(".fam-links li")
    expect(items).to_have_text(texts)
    current = page.locator(".fam-links [aria-current='page']")
    expect(current).to_have_count(1)
    expect(current).to_contain_text("starcore")
    links = page.locator(".fam-links a")
    expect(links).to_have_count(2)
    assert [links.nth(i).get_attribute("href") for i in range(2)] == [STARSTRATA_URL, STARFAULT_URL]
    assert [links.nth(i).get_attribute("target") for i in range(2)] == ["_blank", "_blank"]
    expect(page.locator(".foot-src")).to_have_text(re.compile(r"me/starcore"))


def test_footer_stacks_on_phones(open_page: OpenPage, server_url: str) -> None:
    page = open_page(390, 800)
    goto(page, f"{server_url}zh/#/")
    ys = []
    for i in range(3):
        box = page.locator(".fam-links li").nth(i).bounding_box()
        assert box is not None
        ys.append(box["y"])
    assert ys[0] < ys[1] < ys[2], "家族連結一行一站"
    fam, src = page.locator(".family").bounding_box(), page.locator(".foot-src").bounding_box()
    assert fam and src and src["y"] > fam["y"] + fam["height"] - 1, "原始碼連結在家族導覽下方"


# ---------------------------------------------------------------- 原型審查的細節

TAG_BREAKS_JS = """() => [...document.querySelectorAll('.tag-card a')].flatMap(a => {
  const node = a.lastChild, text = node.textContent, r = document.createRange();
  const tops = [...text].map((_, i) => {
    r.setStart(node, i); r.setEnd(node, i + 1); return r.getBoundingClientRect().top;
  });
  const broken = (top, i) => i && top > tops[i - 1] + 1 && text[i - 1] !== '-';
  return tops.some(broken) ? [text] : [];
})"""


@pytest.mark.parametrize("width", [360, 390])
def test_tag_names_only_wrap_at_hyphens(open_page: OpenPage, server_url: str, width: int) -> None:
    page = open_page(width, 800)
    goto(page, f"{server_url}zh/#/tags")
    loaded(page)
    assert page.evaluate(TAG_BREAKS_JS) == [], "標籤名稱不在字中間拆開"
    gaps = page.evaluate("""[...document.querySelectorAll('.tag-card')].map(c =>
      c.querySelector('p').getBoundingClientRect().top
        - c.querySelector('.n').getBoundingClientRect().bottom)""")
    assert max(gaps) < 4, "說明緊接在名稱下方，不被同列較高的格子往下推"


def test_related_cards_fill_the_row(open_page: OpenPage, server_url: str) -> None:
    page = open_page(1440, 900)
    goto(page, f"{server_url}zh/#/a/Tracer-Cloud/opensre")
    cards_ = page.locator(".related .grid > li")
    grid = page.locator(".related .grid").bounding_box()
    last = cards_.last.bounding_box()
    assert grid and last and cards_.count() == 3
    assert abs(last["x"] + last["width"] - grid["x"] - grid["width"]) < 1, "3 張相關文章排滿一列"


def test_article_details_match_prototype(open_page: OpenPage, server_url: str) -> None:
    page = open_page(1440, 900)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")
    expect(page.locator(".tab.is-on")).to_have_text(re.compile("收藏文章"))
    expect(page.locator(".tab[aria-current]")).to_have_count(0)
    expect(page.locator(".toc a").first).to_have_attribute("aria-current", "true")
    expect(page.locator(".repo-card h2")).to_have_css("border-bottom-width", "1px")
    expect(page.locator(".repo-card dd").first).to_have_css("text-align", "right")
    dt, dd = (page.locator(f".repo-card {s}").first.bounding_box() for s in ("dt", "dd"))
    assert dt and dd and dt["x"] + dt["width"] == dd["x"], "分隔線從標籤連到值，中間不斷開"


def test_article_info_keeps_two_columns_on_phones(open_page: OpenPage, server_url: str) -> None:
    page = open_page(390, 800)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")
    dt, dd = (
        page.locator(".info dt").first.bounding_box(),
        page.locator(".info dd").first.bounding_box(),
    )
    assert dt and dd and abs(dt["y"] - dd["y"]) < 2 and dd["x"] > dt["x"], "標籤在左、值在右"


def test_list_details_match_prototype(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?rating=must")
    expect(page.locator(".summary-line b")).to_have_text("2")
    expect(page.locator("[data-clear]").first).to_have_css("height", "36px")
    card = page.locator("#view .card").first
    expect(card.locator(".c-foot")).to_have_css("border-top-width", "1px")
    expect(card.locator(".sum")).to_have_css("overflow", "visible")
    expect(card.locator(".tag").first).to_have_css("font-size", "13px")


def test_head_desc_has_room_above_the_count(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/tags")
    desc = page.locator(".head-desc").bounding_box()
    count = page.locator(".head-count").bounding_box()
    assert desc and count and count["y"] - desc["y"] - desc["height"] >= 24, "說明與筆數之間留白"


def test_card_tags_sit_above_the_footer(page: Page, base_url: str) -> None:
    goto(page, base_url)
    gaps = page.evaluate("""[...document.querySelectorAll('#listItems .card')].map(c =>
      c.querySelector('.c-foot').getBoundingClientRect().top
        - c.querySelector('.tags').getBoundingClientRect().bottom)""")
    assert len(set(gaps)) == 1, f"每張卡的標籤都貼在頁尾上方 {gaps}"


def test_tag_panel_quick_filter_hides_non_matching_tags(page: Page, base_url: str) -> None:
    """標籤面板內的快速搜尋欄即時篩選標籤與分類。"""
    goto(page, base_url)
    page.click('[data-tagpanel="toggle"]')
    find = page.locator("#tagFind")
    expect(find).to_be_focused()
    find.fill("dev")
    expect(page.locator('#tagPanel [data-tag="devops"]')).to_be_visible()
    expect(page.locator('#tagPanel [data-tag="ai"]')).to_be_hidden()
    # 輸入法取消選字的 Esc 不清空欄位。
    find.dispatch_event("keydown", {"key": "Escape", "isComposing": True, "bubbles": True})
    expect(find).to_have_value("dev")
    find.press("Escape")
    expect(find).to_have_value("")
    expect(page.locator('#tagPanel [data-tag="ai"]')).to_be_visible()


def test_tag_panel_quick_filter_survives_choosing_a_tag(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-tagpanel="toggle"]')
    find = page.locator("#tagFind")
    find.fill("dev")
    page.click('#tagPanel [data-tag="devops"]')
    expect(page).to_have_url(re.compile(r"#/\?tags=devops$"))
    expect_cards(page, 2)
    expect(find).to_have_value("dev")
    expect(page.locator('#tagPanel [data-tag="devops"]')).to_be_visible()
    expect(page.locator('#tagPanel [data-tag="ai"]')).to_be_hidden()


@pytest.mark.parametrize(
    ("site", "stars", "date"),
    [("zh", "208,914 個 star", "發現於 2026-11-24"), ("en", "208,914 stars", "Found 2026-11-24")],
)
def test_mobile_list_view_shows_stars_and_date(
    open_page: OpenPage, server_url: str, site: str, stars: str, date: str
) -> None:
    """手機列表檢視保留精簡的 star 與日期列。"""
    page = open_page(390, 800)
    goto(page, f"{server_url}{site}/")
    page.click("[data-viewopts]")
    page.click('[data-view="list"]')
    meta = page.locator("#listItems .row .r-meta").first
    expect(meta).to_be_visible()
    expect(meta).to_contain_text("202")
    accessible = meta.aria_snapshot()
    assert stars in accessible and date in accessible


def test_search_clear_and_multiword_match(page: Page, base_url: str) -> None:
    """搜尋框清除按鈕與多詞交集比對正常運作。"""
    goto(page, base_url)
    q = page.locator("#q")
    clear = page.locator("#qClear")
    expect(clear).to_be_hidden()
    q.fill("nginx devops")
    expect(clear).to_be_visible()
    items = page.locator("#qList .dd-item")
    expect(items.first.locator("a.dd-link")).to_have_attribute("href", "#/a/nginx/nginx")
    clear.click()
    expect(q).to_have_value("")
    expect(clear).to_be_hidden()
    expect(page.locator("#qPanel")).to_be_hidden()


def open_article_with_code(page: Page, server_url: str) -> None:
    """開啟 nginx 文章，內文沒有程式碼區塊時補上一段。"""

    def inject_code(route: Route) -> None:
        resp = route.fetch()
        data = resp.json()
        if "<pre>" not in data["html"]:
            data["html"] += "<pre><code>echo starcore</code></pre>"
        route.fulfill(response=resp, json=data)

    page.route("**/data/articles/nginx/nginx.json", inject_code)
    goto(page, f"{server_url}zh/#/a/nginx/nginx")


def test_article_code_block_has_copy_button(open_page: OpenPage, server_url: str) -> None:
    """文章內的程式碼區塊提供複製按鈕並回報狀態。"""
    page = open_page(1440, 900)
    page.add_init_script(
        "Object.defineProperty(navigator, 'clipboard', "
        "{ value: { writeText: t => { window.__copied = t; return Promise.resolve(); } } });"
    )
    open_article_with_code(page, server_url)
    btn = page.locator(".md .code-copy").first
    expect(btn).to_be_visible()
    btn.click()
    expect(btn).to_contain_text("已複製")
    assert page.evaluate("window.__copied")


def test_code_copy_failure_is_reported(open_page: OpenPage, server_url: str) -> None:
    page = open_page(1440, 900)
    page.add_init_script(
        "Object.defineProperty(navigator, 'clipboard', "
        "{ value: { writeText: () => Promise.reject(new Error('denied')) } });"
        " document.execCommand = () => false;"
    )
    open_article_with_code(page, server_url)
    btn = page.locator(".md .code-copy").first
    btn.click()
    expect(btn).to_contain_text("複製失敗")
    expect(page.locator("#live")).to_have_text("複製失敗")


@pytest.mark.parametrize("route", ["#/", "#/tags", "#/a/nginx/nginx"])
def test_every_route_has_single_h1_and_unbroken_headings(
    page: Page, base_url: str, route: str
) -> None:
    """每個頁面只有一個 h1，且可見標題不跳級。"""
    goto(page, base_url + route)
    levels: list[int] = page.evaluate(
        "[...document.querySelectorAll('#view h1, #view h2, #view h3, #view h4')]"
        ".filter(e => e.offsetParent !== null || e.classList.contains('sr'))"
        ".map(e => Number(e.tagName[1]))"
    )
    assert levels.count(1) == 1
    assert levels[0] == 1
    for i in range(len(levels) - 1):
        assert levels[i + 1] <= levels[i] + 1, f"{route} skipped heading level: {levels}"


# ---------------------------------------------------------------- 共用層


def test_keyboard_focus_moved_by_script_is_outlined_except_page_titles(
    page: Page, base_url: str
) -> None:
    """鍵盤操作後程式移入焦點的段落標題有外框；換頁時移入焦點的頁面標題沒有。"""
    goto(page, base_url + "#/a/nginx/nginx")
    link = page.locator(".toc a").nth(5)
    toc_id = link.get_attribute("data-toc")
    link.focus()
    page.keyboard.press("Enter")
    page.wait_for_function(f"document.activeElement.id === {toc_id!r}")
    focused_outline = "getComputedStyle(document.activeElement).outlineStyle"
    assert page.evaluate(focused_outline) == "solid"
    page.locator("a.back").focus()
    page.keyboard.press("Enter")
    heading = page.locator("#view h1")
    expect(heading).to_have_text("收藏文章")
    expect(heading).to_be_focused()
    assert page.evaluate(focused_outline) == "none"


def test_empty_state_page_title_uses_the_empty_title_size(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/a/no/such")
    expect(page.locator(".empty h1")).to_have_css("font-size", "20px")


def test_data_requests_revalidate_with_the_server(page: Page, base_url: str) -> None:
    """data/*.json 的網址沒有版本參數，每次讀取都要向伺服器確認。"""
    page.add_init_script("""
      window.__fetches = [];
      const orig = window.fetch;
      window.fetch = (url, opts) => {
        window.__fetches.push([String(url), opts?.cache ?? null]);
        return orig.call(window, url, opts);
      };
    """)
    goto(page, base_url + "#/a/nginx/nginx")
    fetches: list[list[str | None]] = page.evaluate("window.__fetches")
    assert [u for u, _ in fetches if "data/articles/nginx" in str(u)], fetches
    assert all(cache == "no-cache" for _, cache in fetches), fetches


def test_phone_shows_the_first_card_early(open_page: Callable[..., Page], base_url: str) -> None:
    page = open_page(390, 844)
    goto(page, base_url)
    box = page.locator("#listItems .card").first.bounding_box()
    assert box and box["y"] <= 640
    search = page.locator(".search").bounding_box()
    theme = page.locator("#themeBtn").bounding_box()
    assert search and theme
    assert search["x"] + search["width"] == theme["x"] + theme["width"]


@pytest.mark.parametrize("route", ["", "#/tags", "#/a/nginx/nginx"])
def test_touch_targets(open_page: Callable[..., Page], base_url: str, route: str) -> None:
    """從控制項中心往上下各量到點不到為止。

    標籤相隔 6px，放大到 44px 會和相鄰的標籤重疊，只要求 32px。分段按鈕會被外框裁切，不在此列。
    """
    page = open_page(390, 844, touch=True)
    goto(page, base_url + route)
    measure = """els => els.filter(e => e.checkVisibility()).map(e => {
        e.scrollIntoView({ block: 'center', inline: 'center' });
        const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
        const hit = d => e.contains(document.elementFromPoint(x, y + d));
        let up = 0, down = 0;
        while (up < 44 && hit(-up - 1)) up++;
        while (down < 44 && hit(down + 1)) down++;
        return [e.textContent.trim().slice(0, 20), up + down + 1];
    })"""
    controls = page.locator(".brand, .theme-btn, .tab, .btn, .tag-btn, .link-btn, a.fam-btn")
    sizes = controls.evaluate_all(measure)
    assert sizes and [s for s in sizes if s[1] < 43] == []
    assert [s for s in page.locator(".tag").evaluate_all(measure) if s[1] < 32] == []


def test_mobile_view_and_sort_are_collapsed_until_opened(
    open_page: Callable[..., Page], base_url: str
) -> None:
    page = open_page(390, 844)
    goto(page, base_url)
    name = page.locator("#listItems .name").first.bounding_box()
    assert name and name["y"] + name["height"] <= 844, "第一篇的標題在首屏內"
    toggle, sort = page.locator("[data-viewopts]"), page.locator('[data-sort="stars"]')
    expect(toggle).to_have_attribute("aria-expanded", "false")
    expect(sort).to_be_hidden()
    toggle.click()
    expect(toggle).to_have_attribute("aria-expanded", "true")
    sort.click()
    # 重繪後維持展開，焦點留在按下的按鈕。
    expect(sort).to_be_focused()
    expect(page.locator(".summary-line")).to_contain_text("star")
    toggle.click()
    expect(sort).to_be_hidden()
    page.set_viewport_size({"width": 1280, "height": 844})
    expect(toggle).to_be_hidden()
    expect(sort).to_be_visible()
