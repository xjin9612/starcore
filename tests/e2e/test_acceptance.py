"""docs/pages.md 驗收清單中，test_pages.py 沒有涵蓋的項目。"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any
from urllib.parse import quote

import pytest
from playwright.sync_api import Page, Route, expect

from tests.e2e.conftest import (
    GITHUB_REPO,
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
    patch_json,
)

pytestmark = pytest.mark.e2e


def card(page: Page, title: str) -> Any:
    return page.locator("#view .card", has=page.locator(".name", has_text=title))


# ---------------------------------------------------------------- 1. 列表


@pytest.mark.parametrize(
    ("rating", "label", "count"),
    [("must", "必備", 2), ("rec", "推薦", 4), ("ref", "參考", 2), ("watch", "觀望", 2)],
)
def test_each_rating(page: Page, base_url: str, rating: str, label: str, count: int) -> None:
    goto(page, base_url)
    page.click(f'[data-rating="{rating}"]')
    expect_cards(page, count)
    expect(page.locator(f'[data-rating="{rating}"]')).to_have_attribute("aria-pressed", "true")
    expect(page.locator(".summary-line")).to_have_text(
        f"{label}・共 {count} 篇・依發現日期由新到舊"
    )
    ratings = page.locator("#view .card .rating .sr").all_inner_texts()
    assert ratings == [f"推薦程度：{label}"] * count


def test_conditions_round_trip_through_url(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?tags=ai&rating=rec&sort=stars")
    assert [t for t in page.locator("#view .card .name").all_inner_texts()] == [
        "Firecrawl",
        "diagram-design",
    ]
    expect(page.locator(".summary-line")).to_have_text("推薦・ai・共 2 篇・依 star 數由多到少")
    page.click('[data-sort="new"]')
    expect(page).to_have_url(re.compile(r"#/\?tags=ai&rating=rec$"))


def test_newest_first_and_stars_unknown_last(page: Page, base_url: str) -> None:
    def no_stars(data: Any) -> Any:
        for item in data["items"]:
            if item["repo"] == "nginx/nginx":
                item["repo_meta"] = {"missing": True}
        return data

    patch_json(page, "articles", no_stars)
    goto(page, base_url)
    dates = page.evaluate(
        "[...document.querySelectorAll('#view .card .c-foot span:first-child')]"
        ".map(e => e.textContent.match(/\\d{4}-\\d{2}-\\d{2}/)[0])"
    )
    assert dates == sorted(dates, reverse=True)
    page.click('[data-sort="stars"]')
    expect(page.locator("#view .card .name").last).to_have_text("NGINX")


def test_recent_count_uses_local_calendar_days(page: Page, base_url: str) -> None:
    """近 30 天是本地日期的今天往前 29 天到今天，不含未來的日期。"""
    # Asia/Taipei 已是 11-25，UTC 還是 11-24
    page.clock.set_fixed_time(datetime.fromisoformat("2026-11-25T00:30:00+08:00"))
    dates = {
        "firecrawl/firecrawl": "2026-11-26",
        "obra/superpowers": "2026-11-25",
        "nginx/nginx": "2026-10-27",
        "toeverything/AFFiNE": "2026-10-26",
    }

    def change(data: Any) -> Any:
        for item in data["items"]:
            item["discovered"] = dates.get(item["repo"], "2025-01-01")
        return data

    patch_json(page, "articles", change)
    goto(page, base_url)
    assert kpi_values(page)[2] == "2"


def test_rating_pips_are_hidden_from_screen_readers(page: Page, base_url: str) -> None:
    goto(page, base_url)
    expect(page.locator("#view .card .rating .pips")).to_have_count(10)
    expect(page.locator('#view .rating .pips:not([aria-hidden="true"])')).to_have_count(0)
    expect(page.locator("#view .card .rating .sr").first).to_have_text("推薦程度：推薦")


def test_card_tag_keeps_focus_on_clicked_card(page: Page, base_url: str) -> None:
    goto(page, base_url)
    card(page, "diagram-design").locator('[data-tag="ai"]').click()
    expect_cards(page, 7)
    expect(card(page, "diagram-design").locator('[data-tag="ai"]')).to_be_focused()


def test_offscreen_card_tag_returns_focus_to_filters(open_page: OpenPage, base_url: str) -> None:
    page = open_page(390, 800)
    goto(page, base_url)
    card(page, "OpenSRE").locator('[data-tag="ai"]').press("Enter")
    expect_cards(page, 7)
    expect(page.locator('[data-tagpanel="toggle"]')).to_be_focused()
    expect(page.locator('[data-tagpanel="toggle"]')).to_be_in_viewport()


# ---------------------------------------------------------------- 2. 標籤面板


def test_tag_panel_counts_follow_conditions_and_esc_restores_focus(
    page: Page, base_url: str
) -> None:
    goto(page, base_url)
    toggle = page.locator('[data-tagpanel="toggle"]')
    toggle.click()
    expect(toggle).to_have_attribute("aria-expanded", "true")
    python = page.locator('#tagPanel [data-tag="python"]')
    expect(python.locator(".n")).to_have_text("4")
    page.click('[data-rating="must"]')
    expect(python.locator(".n")).to_have_text("0")
    expect(python).to_be_disabled()
    expect(page.locator("#tagPanel")).to_be_visible()
    expect(page.locator('[data-rating="must"]')).to_be_focused()
    page.keyboard.press("Escape")
    expect(page.locator("#tagPanel")).to_be_hidden()
    expect(toggle).to_be_focused()
    expect(toggle).to_have_attribute("aria-expanded", "false")


def test_esc_outside_the_filters_leaves_the_tag_panel_open(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-tagpanel="toggle"]')
    panel = page.locator("#tagPanel")
    expect(panel).to_be_visible()
    q = page.locator("#q")
    q.fill("nginx")
    expect(page.locator("#qPanel")).to_be_visible()
    page.keyboard.press("Escape")
    expect(page.locator("#qPanel")).to_be_hidden()
    expect(q).to_be_focused()
    expect(panel).to_be_visible()
    link = page.locator("#listItems .name a").first
    link.focus()
    page.keyboard.press("Escape")
    expect(link).to_be_focused()
    expect(panel).to_be_visible()


# ---------------------------------------------------------------- 3. 空狀態


# 記下 #live 每一次改寫的內容
LIVE_LOG_JS = """() => {
  window.liveLog = [];
  const live = document.querySelector('#live');
  new MutationObserver(() => window.liveLog.push(live.textContent))
    .observe(live, { childList: true, characterData: true, subtree: true });
}"""


def test_retry_after_load_failure(page: Page, base_url: str, trackers: dict[Page, Tracker]) -> None:
    fail_data(page)
    page.goto(base_url)
    expect(page.locator("[data-retry]")).to_be_visible()
    page.evaluate(LIVE_LOG_JS)
    page.click("[data-retry]")
    expect(page.locator("#view h1")).to_be_focused()
    expect(page.locator("#view h1")).to_have_text("資料讀取失敗")
    page.wait_for_function("liveLog.at(-1) === '資料讀取失敗'")
    assert page.evaluate("liveLog[0]") == "載入中", "再次失敗也要重新念出"
    page.unroute("**/data/**")
    page.click("[data-retry]")
    expect_cards(page, 10)
    expect(page.locator("#view h1")).to_be_focused()
    expect(page.locator("#live")).to_have_text("已載入")
    trackers[page].errors.clear()
    trackers[page].failed.clear()


def test_skeleton_is_announced(page: Page, base_url: str) -> None:
    hold_data(page)
    page.goto(base_url)
    expect(page.locator(".sk-card").first).to_be_attached()
    expect(page.locator("#view")).to_have_attribute("aria-busy", "true")
    expect(page.locator("#live")).to_have_text("載入中")


SK_SEEN_JS = """
window.skSeen = false;
new MutationObserver(() => { if (document.querySelector('.sk')) window.skSeen = true; })
  .observe(document, { childList: true, subtree: true });
"""


def test_skeleton_waits_150ms(page: Page, base_url: str) -> None:
    page.clock.install(time=NOW)
    page.clock.pause_at(NOW)
    hold_data(page)
    page.goto(base_url)
    page.clock.run_for(149)
    expect(page.locator("#view .sk")).to_have_count(0)
    page.clock.run_for(1)
    expect(page.locator("#view .sk-card").first).to_be_attached()


def test_fast_load_never_shows_skeleton(page: Page, base_url: str) -> None:
    page.clock.install(time=NOW)
    page.clock.pause_at(NOW)
    page.add_init_script(SK_SEEN_JS)
    page.goto(base_url)
    expect_cards(page, 10)
    page.clock.run_for(1000)
    assert page.evaluate("window.skSeen") is False


# ---------------------------------------------------------------- 4. 標籤總覽


def test_tags_overview(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/tags")
    headings = page.evaluate(
        "[...document.querySelectorAll('.tag-cat h2')].map(h => h.firstChild.textContent)"
    )
    expect(page.locator(".tag-cat h2 small")).to_have_text(["每篇至少選一個"])
    expect(page.locator(".head-count")).to_have_text("共 6 個分類、44 個標籤・0 篇的標籤以淡色顯示")
    assert headings == [
        "程式語言 & 框架",
        "項目類型",
        "領域分類",
        "專案狀態",
        "使用目的",
        "特殊標記",
    ]
    python = page.locator(".tag-card", has=page.locator('a[href$="tags=python"]'))
    expect(python.locator(".n")).to_have_text("4 篇")
    vue = page.locator(".tag-card", has=page.locator('a[href$="tags=vue"]'))
    expect(vue).to_have_class(re.compile(r"\bzero\b"))
    expect(vue.locator(".n")).to_have_text("0 篇")
    vue.locator("a").click()
    expect(page.locator(".empty")).to_be_visible()
    assert cards(page) == 0


# ---------------------------------------------------------------- 5. 文章頁


def test_article_page_basics(page: Page, base_url: str) -> None:
    goto(page, base_url)
    card(page, "NGINX").locator(".name a").click()
    expect(page.locator(".a-head h1")).to_be_focused()
    expect(page).to_have_title("NGINX · starcore")
    loaded(page)
    info = page.locator(".info")
    expect(info.locator('a[href="https://nginx.org"]')).to_have_attribute("target", "_blank")
    expect(info.locator('a[href="https://github.com/nginx/nginx"]')).to_have_attribute(
        "rel", "noopener noreferrer"
    )
    expect(page.locator(".a-badges .rating .sr")).to_have_text("推薦程度：必備")
    tags = page.locator(".a-tags a").all_inner_texts()
    assert tags == ["#cpp", "#backend", "#devops", "#production"]


def test_toc_marks_current_section(open_page: OpenPage, base_url: str) -> None:
    page = open_page(1440, 700)
    goto(page, base_url + "#/a/nginx/nginx")
    third = page.locator(".toc a").nth(2)
    page.evaluate(f"document.getElementById({third.get_attribute('data-toc')!r}).scrollIntoView()")
    expect(third).to_have_attribute("aria-current", "true")
    expect(page.locator('.toc a[aria-current="true"]')).to_have_count(1)


@pytest.mark.parametrize("height", [700, 1200])
def test_toc_marks_last_section_at_page_bottom(
    open_page: OpenPage, base_url: str, height: int
) -> None:
    page = open_page(1440, height)
    goto(page, base_url + "#/a/nginx/nginx")
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    expect(page.locator(".toc a").last).to_have_attribute("aria-current", "true")
    expect(page.locator('.toc a[aria-current="true"]')).to_have_count(1)


def test_repo_card_states(page: Page, base_url: str) -> None:
    patch_json(page, "meta", lambda d: d | {"repo_meta_at": "2026-11-25T12:00:00Z"})
    goto(page, base_url + "#/a/obra/superpowers")
    rows = dict(
        zip(
            page.locator(".repo-card dt").all_inner_texts(),
            page.locator(".repo-card dd").all_inner_texts(),
            strict=True,
        )
    )
    assert rows == {
        "star": "325,783",
        "語言": "Shell",
        "授權": "不明",
        "最後更新": "2026-11-24",
        "狀態": "維護中",
    }
    expect(page.locator(".repo-card .rc-foot")).to_contain_text("2026-11-25 08:10")


def test_missing_repo(page: Page, base_url: str) -> None:
    def missing(data: Any) -> Any:
        for item in data["items"]:
            if item["repo"] == "nginx/nginx":
                item["repo_meta"] = {"missing": True, "fetched_at": "2026-11-25T00:10:00+00:00"}
        return data

    patch_json(page, "articles", missing)
    goto(page, base_url + "#/a/nginx/nginx")
    expect(page.locator(".repo-card .rc-missing")).to_contain_text("目前查不到這個 repo 的資訊")
    expect(page.locator(".repo-card dl")).to_have_count(0)


def test_archived_and_trending_flags(page: Page, base_url: str) -> None:
    goto(page, base_url)
    expect(card(page, "legacy-sync").locator(".flag.archived")).to_have_text("已封存")
    flag = card(page, "superpowers").locator(".flag.trending")
    boards = "GitHub Trending：日榜 全部語言、週榜 Python"
    expect(flag.locator("[aria-hidden]")).to_have_text("Trending")
    expect(flag).to_have_attribute("title", boards)
    expect(flag.locator(".sr")).to_have_text(boards)
    expect(card(page, "NGINX").locator(".flag")).to_have_count(0)
    expect(page.locator(".kpi dd.warn")).to_be_visible()
    assert kpi_values(page)[3] == "1"
    goto(page, base_url + "#/a/example-org/legacy-sync")
    expect(page.locator(".a-badges .flag.archived")).to_be_visible()
    expect(page.locator(".repo-card dd.warn")).to_have_text("已封存")
    goto(page, base_url + "#/a/obra/superpowers")
    expect(page.locator(".a-badges .flag.trending")).to_have_attribute("title", boards)
    # 手機看不到 title，標頭卡的基本資訊直接寫出來。
    expect(page.locator(".info dd").last).to_have_text(boards)


def test_trending_without_boards_shows_only_the_flag(page: Page, base_url: str) -> None:
    """部署期間新的 app.js 可能讀到沒有 trending_boards 的 articles.json。"""

    def old(route: Route) -> None:
        body = route.fetch().json()
        for item in body["items"]:
            del item["trending_boards"]
        route.fulfill(json=body)

    page.route("**/data/articles.json", old)
    goto(page, base_url)
    expect(card(page, "superpowers").locator(".flag.trending")).to_have_text("Trending")
    goto(page, base_url + "#/a/obra/superpowers")
    expect(page.locator(".a-badges .flag.trending")).to_have_text("Trending")
    expect(page.locator(".info dt").filter(has_text="Trending")).to_have_count(0)


def test_trending_flag_shows_the_data_date(page: Page, base_url: str, server_url: str) -> None:
    def dated(route: Route) -> None:
        route.fulfill(json=route.fetch().json() | {"trending_date": "2026-11-24"})

    page.route("**/data/meta.json", dated)
    goto(page, base_url)
    flag = card(page, "superpowers").locator(".flag.trending")
    expect(flag).to_have_attribute(
        "title", "2026-11-24 的 GitHub Trending：日榜 全部語言、週榜 Python"
    )
    goto(page, server_url + "en/#/?view=list")
    expect(page.locator(".flag.trending").first).to_have_attribute(
        "title", re.compile(r"^GitHub Trending on 2026-11-24: all languages \((daily|weekly)\)")
    )


def test_not_found_page_takes_focus(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.evaluate("location.hash = '#/a/no/such'")
    heading = page.locator("#view h1")
    expect(heading).to_have_text("找不到這篇文章")
    expect(heading).to_be_focused()
    expect(page).to_have_title("no/such · starcore")


def test_article_load_error_takes_focus_and_has_back_button(
    page: Page, base_url: str, trackers: dict[Page, Tracker]
) -> None:
    goto(page, base_url + "#/?rating=must")
    page.route("**/data/articles/**", lambda route: route.abort())
    card(page, "NGINX").locator(".name a").click()
    heading = page.locator("#view h1")
    expect(heading).to_have_text("資料讀取失敗")
    expect(heading).to_be_focused()
    expect(page.locator(".back")).to_have_text("返回收藏文章（必備）")
    page.click(".back")
    expect(page).to_have_url(re.compile(r"#/\?rating=must$"))
    expect_cards(page, 2)
    trackers[page].errors.clear()
    trackers[page].failed.clear()


def test_in_article_anchor_jumps_without_routing(page: Page, base_url: str) -> None:
    target: dict[str, str] = {}

    def add_link(doc: Any) -> Any:
        target["id"] = doc["toc"][5]["id"]
        doc["html"] = f'<p><a href="#{quote(target["id"])}">jump</a></p>' + doc["html"]
        return doc

    patch_json(page, "articles/nginx/nginx", add_link)
    goto(page, base_url + "#/a/nginx/nginx")
    entries = page.evaluate("history.length")
    page.get_by_role("link", name="jump").click()
    page.wait_for_function(f"document.activeElement.id === {target['id']!r}")
    assert page.url.endswith("#/a/nginx/nginx")
    assert page.evaluate("history.length") == entries
    expect(page.locator(".a-head h1")).to_have_text("NGINX")


@pytest.mark.parametrize(
    ("route", "url", "title"),
    [
        ("#/tags/", "#/tags/", "標籤 · starcore"),
        ("#/a/nginx/nginx/", "#/a/nginx/nginx/", "NGINX · starcore"),
        ("#/a/", "#/", "收藏文章 · starcore"),
        ("#/nope", "#/", "收藏文章 · starcore"),
        ("#/nope?tags=ai", "#/", "收藏文章 · starcore"),
    ],
)
def test_route_trailing_slash_and_unknown_paths(
    page: Page, base_url: str, route: str, url: str, title: str
) -> None:
    goto(page, base_url + route)
    expect(page).to_have_title(title)
    assert page.url.endswith(url), page.url
    if url == "#/":
        expect_cards(page, 10)


def test_skip_link_moves_focus_without_routing(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?tags=ai")
    card(page, "Firecrawl").locator(".name a").click()
    expect(page.locator(".a-head h1")).to_be_focused()
    loaded(page)
    entries = page.evaluate("history.length")
    page.focus(".skip")
    page.keyboard.press("Enter")
    expect(page.locator("#main")).to_be_focused()
    assert page.url.endswith("#/a/firecrawl/firecrawl")
    assert page.evaluate("history.length") == entries
    expect(page.locator(".a-head h1")).to_have_text("Firecrawl")
    page.go_back()
    expect(page).to_have_url(re.compile(r"#/\?tags=ai$"))


# ---------------------------------------------------------------- 6. 返回還原


def test_back_restores_tag_panel_and_reload_restores_list(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-tagpanel="toggle"]')
    page.click('#tagPanel [data-tag="ai"]')
    expect_cards(page, 7)
    card(page, "Firecrawl").locator(".name a").click()
    expect(page.locator(".a-head h1")).to_be_visible()
    page.go_back()
    expect(page).to_have_url(re.compile(r"#/\?tags=ai$"))
    expect(page.locator("#tagPanel")).to_be_visible()
    page.reload()
    loaded(page)
    expect_cards(page, 7)
    expect(page.locator("#tagPanel")).to_be_visible()
    expect(card(page, "Firecrawl").locator(".name a")).to_be_focused()


def test_browser_back_from_article(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?rating=watch")
    card(page, "OpenSRE").locator(".name a").click()
    expect(page.locator(".back")).to_contain_text("返回收藏文章（觀望）")
    page.go_back()
    expect(page).to_have_url(re.compile(r"#/\?rating=watch$"))
    expect_cards(page, 2)


def test_filters_do_not_add_history_entries(page: Page, base_url: str) -> None:
    goto(page, base_url)
    entries = page.evaluate("history.length")
    page.click('[data-rating="rec"]')
    expect_cards(page, 4)
    page.click('[data-sort="stars"]')
    expect(page.locator('[data-sort="stars"]')).to_have_attribute("aria-pressed", "true")
    card(page, "Firecrawl").locator('[data-tag="ai"]').click()
    expect_cards(page, 2)
    page.click('[data-tagpanel="toggle"]')
    page.click('#tagPanel [data-tag="self-hosted"]')
    expect_cards(page, 1)
    page.click(".filters [data-clear]")
    expect_cards(page, 10)
    expect(page).to_have_url(re.compile(r"#/\?sort=stars$"))
    assert page.evaluate("history.length") == entries


def test_new_page_scrolls_to_top_and_sets_title(open_page: OpenPage, base_url: str) -> None:
    page = open_page(1440, 700)
    goto(page, base_url)
    expect(page).to_have_title("收藏文章 · starcore")
    page.evaluate("window.scrollTo(0, 600)")
    page.wait_for_function("scrollY > 0")
    card(page, "OpenSRE").locator(".name a").click()
    expect(page.locator(".a-head h1")).to_be_focused()
    assert page.evaluate("scrollY") == 0
    page.click('.tab[href="#/tags"]')
    expect(page.locator("#view h1")).to_have_text("標籤")
    expect(page.locator("#view h1")).to_be_focused()
    expect(page).to_have_title("標籤 · starcore")


def test_tag_on_related_card_opens_new_list_page(page: Page, base_url: str) -> None:
    goto(page, base_url)
    card(page, "OpenSRE").locator(".name a").click()
    expect(page.locator(".a-head h1")).to_have_text("OpenSRE")
    loaded(page)
    page.locator('.related .card [data-tag="python"]').first.click()
    expect(page).to_have_url(re.compile(r"#/\?tags=python$"))
    expect_cards(page, 4)
    expect(page.locator("#view h1")).to_be_focused()
    page.go_back()
    expect(page).to_have_url(re.compile(r"#/a/Tracer-Cloud/opensre$"))
    expect(page.locator(".a-head h1")).to_have_text("OpenSRE")


def test_back_label_spacing(page: Page, base_url: str, base_url_en: str) -> None:
    goto(page, base_url_en)
    card(page, "NGINX").locator(".name a").click()
    expect(page.locator(".back")).to_have_text("Back to Articles")
    goto(page, base_url + "#/a/obra/superpowers")
    page.locator(".related .card .name a").first.click()
    expect(page.locator(".a-head h1")).to_have_text("diagram-design")
    expect(page.locator(".back")).to_have_text("返回 superpowers")


# ---------------------------------------------------------------- 7. 搜尋


def test_search_keyboard_and_no_results(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.keyboard.press("/")
    expect(page.locator("#q")).to_be_focused()
    page.keyboard.type("tracer-cloud")
    expect(page.locator(".dd-item")).to_have_count(1)  # repo 名稱
    page.fill("#q", "")
    page.keyboard.type("ai")
    items = page.locator(".dd-item")
    expect(items.first).to_have_attribute("aria-selected", "true")
    page.keyboard.press("ArrowDown")
    expect(items.nth(1)).to_have_attribute("aria-selected", "true")
    page.keyboard.press("ArrowUp")
    expect(items.first).to_have_attribute("aria-selected", "true")
    page.keyboard.press("Escape")
    expect(page.locator("#qPanel")).to_be_hidden()
    page.fill("#q", "完全不存在的字")
    expect(page.locator(".dd-empty")).to_have_text("找不到符合「完全不存在的字」的文章")


def test_search_ignores_keys_while_composing(page: Page, base_url: str) -> None:
    goto(page, base_url)
    url = page.url
    page.fill("#q", "ai")
    expect(page.locator(".dd-item").first).to_be_visible()
    # 結束組字的按鍵可能只帶 keyCode 229，isComposing 是 false。
    for init in ({"isComposing": True}, {"keyCode": 229}):
        for key in ("Enter", "Escape"):
            page.locator("#q").dispatch_event("keydown", {"key": key} | init)
    expect(page.locator("#q")).to_have_value("ai")
    expect(page.locator("#qPanel")).to_be_visible()
    expect(page).to_have_url(url)


def test_search_retry_after_index_failure(
    page: Page, base_url: str, trackers: dict[Page, Tracker]
) -> None:
    fail_data(page)
    page.goto(base_url)
    expect(page.locator("[data-retry]")).to_be_visible()
    page.click("#q")
    page.keyboard.type("nginx")
    retry = page.locator("#qRetry")
    expect(retry).to_be_visible()
    expect(page.locator(".dd-empty span")).to_have_text("文章索引讀取失敗")
    page.unroute("**/data/**")
    retry.focus()
    expect(retry).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator(".dd-item").first).to_contain_text("NGINX")
    expect(page.locator("#q")).to_be_focused()
    trackers[page].errors.clear()
    trackers[page].failed.clear()


# ---------------------------------------------------------------- 8. 主題


def test_theme_persists_and_follows_system(open_page: OpenPage, base_url: str) -> None:
    page = open_page(scheme="dark")
    goto(page, base_url)
    background = "getComputedStyle(document.body).backgroundColor"
    assert page.evaluate(background) == "rgb(11, 18, 32)"  # 跟隨系統的深色
    page.click("#themeBtn")
    assert page.evaluate(background) == "rgb(243, 246, 250)"
    page.reload()
    assert page.evaluate("document.documentElement.dataset.theme") == "light"
    loaded(page)
    expect(page.locator("#themeBtn .sr")).to_have_text("主題：淺色")


def test_theme_is_applied_before_first_paint(page: Page, base_url: str) -> None:
    page.add_init_script("localStorage.setItem('starcore-theme', 'dark')")
    # app.js 不回應：<body> 出現時只有 index.html 開頭的內嵌腳本執行過
    page.route(re.compile(r"/app\.js(\?|$)"), lambda route: None)
    page.goto(base_url, wait_until="commit")
    page.wait_for_function("document.body !== null")
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"


# ---------------------------------------------------------------- 9. 英文介面


def test_english_labels(page: Page, base_url_en: str) -> None:
    goto(page, base_url_en)
    expect(page.locator('[data-rating="must"]')).to_have_text("Must-have")
    expect(page.locator(".foot-src")).to_have_attribute("href", f"https://github.com/{GITHUB_REPO}")
    goto(page, base_url_en + "#/a/nginx/nginx")
    expect(page).to_have_title("NGINX · starcore")
    expect(page.locator("html")).to_have_attribute("lang", "en")


# ---------------------------------------------------------------- 10. 寬度


@pytest.mark.parametrize("width", [360, 1440])
def test_footer_sticks_to_bottom(open_page: OpenPage, server_url: str, width: int) -> None:
    page = open_page(width, 1200)
    goto(page, server_url + "empty-zh/")
    bottom = page.evaluate("document.querySelector('.foot').getBoundingClientRect().bottom")
    assert bottom == pytest.approx(1200, abs=1)
