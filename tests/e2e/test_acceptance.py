"""docs/pages.md 驗收清單中，原型 72 項檢查沒有涵蓋的項目。"""

from __future__ import annotations

import re
from typing import Any

import pytest
from playwright.sync_api import Page, expect

from tests.e2e.conftest import (
    GITHUB_REPO,
    OpenPage,
    Tracker,
    cards,
    expect_cards,
    fail_data,
    goto,
    loaded,
    patch_json,
)

pytestmark = pytest.mark.e2e


def card(page: Page, title: str) -> Any:
    return page.locator("#view .card", has=page.locator(".name", has_text=title))


# ---------------------------------------------------------------- 1. 列表


@pytest.mark.parametrize(
    ("rating", "label", "count"),
    [("must", "必備", 2), ("rec", "推薦", 4), ("ref", "可參考", 2), ("watch", "觀望", 2)],
)
def test_each_rating(page: Page, base_url: str, rating: str, label: str, count: int) -> None:
    goto(page, base_url)
    page.click(f'[data-rating="{rating}"]')
    expect_cards(page, count)
    expect(page.locator(f'[data-rating="{rating}"]')).to_have_attribute("aria-pressed", "true")
    expect(page.locator(".summary-line")).to_have_text(f"{label}・共 {count} 篇")
    ratings = page.locator("#view .card .rating .sr").all_inner_texts()
    assert ratings == [f"推薦程度：{label}"] * count


def test_conditions_round_trip_through_url(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?tags=ai&rating=rec&sort=stars")
    assert [t for t in page.locator("#view .card .name").all_inner_texts()] == [
        "Firecrawl",
        "diagram-design",
    ]
    expect(page.locator(".summary-line")).to_have_text("推薦・ai・共 2 篇")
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
    page.locator("#tagPanel .tchip:not(:disabled)").first.focus()
    page.keyboard.press("Escape")
    expect(page.locator("#tagPanel")).to_be_hidden()
    expect(toggle).to_be_focused()
    expect(toggle).to_have_attribute("aria-expanded", "false")


# ---------------------------------------------------------------- 3. 空狀態


def test_retry_after_load_failure(page: Page, base_url: str, trackers: dict[Page, Tracker]) -> None:
    fail_data(page)
    page.goto(base_url)
    expect(page.locator("[data-retry]")).to_be_visible()
    page.unroute("**/data/**")
    page.click("[data-retry]")
    expect_cards(page, 10)
    trackers[page].errors.clear()


def test_skeleton_is_announced(page: Page, base_url: str) -> None:
    page.route("**/data/**", lambda route: None)
    page.goto(base_url)
    expect(page.locator(".sk-card").first).to_be_attached()
    expect(page.locator("#view")).to_have_attribute("aria-busy", "true")
    expect(page.locator("#live")).to_have_text("載入中")


# ---------------------------------------------------------------- 4. 標籤總覽


def test_tags_overview(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/tags")
    headings = page.evaluate(
        "[...document.querySelectorAll('.tag-cat h3')].map(h => h.firstChild.textContent)"
    )
    expect(page.locator(".tag-cat h3 small")).to_have_text(["每篇必有一個"])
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
    expect(page.locator(".a-head h2")).to_be_focused()
    expect(page).to_have_title("NGINX・starcore")
    loaded(page)
    info = page.locator(".info")
    expect(info.locator('a[href="https://nginx.org"]')).to_have_attribute("target", "_blank")
    expect(info.locator('a[href="https://github.com/nginx/nginx"]')).to_have_attribute(
        "rel", "noopener noreferrer"
    )
    expect(page.locator(".a-badges .rating .sr")).to_have_text("推薦程度：必備")
    tags = page.locator(".a-tags a").all_inner_texts()
    assert tags == ["#cpp", "#backend", "#devops", "#stable", "#production"]


def test_toc_marks_current_section(open_page: OpenPage, base_url: str) -> None:
    page = open_page(1440, 700)
    goto(page, base_url + "#/a/nginx/nginx")
    third = page.locator(".toc a").nth(2)
    page.evaluate(f"document.getElementById({third.get_attribute('data-toc')!r}).scrollIntoView()")
    expect(third).to_have_attribute("aria-current", "true")
    expect(page.locator('.toc a[aria-current="true"]')).to_have_count(1)


def test_repo_card_states(page: Page, base_url: str) -> None:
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
    expect(card(page, "superpowers").locator(".flag.trending")).to_have_text("今日上榜")
    expect(card(page, "NGINX").locator(".flag")).to_have_count(0)
    expect(page.locator(".kpi dd.warn")).to_have_text("1")
    goto(page, base_url + "#/a/example-org/legacy-sync")
    expect(page.locator(".a-badges .flag.archived")).to_be_visible()
    expect(page.locator(".repo-card dd.warn")).to_have_text("已封存")
    goto(page, base_url + "#/a/obra/superpowers")
    expect(page.locator(".a-badges .flag.trending")).to_have_text("今日上榜")


# ---------------------------------------------------------------- 6. 返回還原


def test_back_restores_tag_panel_and_reload_restores_list(page: Page, base_url: str) -> None:
    goto(page, base_url)
    page.click('[data-tagpanel="toggle"]')
    page.click('#tagPanel [data-tag="ai"]')
    expect_cards(page, 7)
    card(page, "Firecrawl").locator(".name a").click()
    expect(page.locator(".a-head h2")).to_be_visible()
    page.go_back()
    expect(page).to_have_url(re.compile(r"#/\?tags=ai$"))
    expect(page.locator("#tagPanel")).to_be_visible()
    page.reload()
    loaded(page)
    expect_cards(page, 7)
    expect(page.locator("#tagPanel")).to_be_visible()


def test_browser_back_from_article(page: Page, base_url: str) -> None:
    goto(page, base_url + "#/?rating=watch")
    card(page, "OpenSRE").locator(".name a").click()
    expect(page.locator(".back")).to_contain_text("返回收藏文章（觀望）")
    page.go_back()
    expect(page).to_have_url(re.compile(r"#/\?rating=watch$"))
    expect_cards(page, 2)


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
    page.wait_for_function("idxState === 'error'")
    page.unroute("**/data/**")
    retry.focus()
    expect(retry).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator(".dd-item").first).to_contain_text("NGINX")
    expect(page.locator("#q")).to_be_focused()
    trackers[page].errors.clear()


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


def test_theme_is_applied_before_first_paint(open_page: OpenPage, base_url: str) -> None:
    page = open_page()
    page.add_init_script("localStorage.setItem('starcore-theme', 'dark')")
    themes: list[str] = []
    page.on(
        "domcontentloaded",
        lambda p: themes.append(p.evaluate("document.documentElement.dataset.theme")),
    )
    page.goto(base_url)
    loaded(page)
    assert themes == ["dark"]


# ---------------------------------------------------------------- 9. 英文介面


def test_english_labels(page: Page, base_url_en: str) -> None:
    goto(page, base_url_en)
    expect(page.locator('[data-rating="must"]')).to_have_text("Must-have")
    expect(page.locator(".gh-link")).to_have_attribute("href", f"https://github.com/{GITHUB_REPO}")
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
