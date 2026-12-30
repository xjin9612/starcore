"""每個頁面與狀態在兩種介面語言 × 淺色、深色主題下的檢查：文字對比與橫向捲軸。

docs/pages.md 驗收清單要求每一項都在四種組合下檢查；英文介面沒有中文另見 test_pages.py。
"""

from __future__ import annotations

from collections.abc import Callable

import pytest
from playwright.sync_api import Page, expect

from tests.e2e.conftest import OpenPage, Tracker, fail_data, goto, loaded

pytestmark = pytest.mark.e2e

# 看得到的文字逐一比對前景色與實際背景色（往上疊合半透明的背景）。
# 停用的控制項與只給螢幕閱讀器的文字不在 WCAG 對比要求內；背景是圖片時無法計算，略過。
CONTRAST_JS = """() => {
  const parse = c => {
    const m = c.match(/rgba?\\(([^)]+)\\)/);
    if (!m) return null;
    const p = m[1].split(/[\\s,\\/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const over = (top, bottom) => {
    const a = top.a + bottom.a * (1 - top.a);
    const mix = k => (top[k] * top.a + bottom[k] * bottom.a * (1 - top.a)) / (a || 1);
    return { r: mix('r'), g: mix('g'), b: mix('b'), a };
  };
  const lum = c => {
    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  };
  const background = el => {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage !== 'none') return null;
      const c = parse(s.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; }
    }
    let bg = { r: 255, g: 255, b: 255, a: 1 };
    for (const c of layers.reverse()) bg = over(c, bg);
    return bg;
  };
  const skip = el => el.closest('.sr, [disabled], [aria-disabled="true"], .sk, svg');
  const out = [];
  let checked = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const el = n.parentElement;
    if (!n.textContent.trim() || !el || skip(el)) continue;
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    if (!r.width || !r.height || s.visibility === 'hidden' || !el.checkVisibility()) continue;
    const fg = parse(s.color), bg = background(el);
    if (!fg || !bg) continue;
    checked++;
    const L1 = lum(over(fg, bg)), L2 = lum(bg);
    const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const size = parseFloat(s.fontSize), bold = parseInt(s.fontWeight, 10) >= 700;
    const need = size >= 24 || (size >= 18.66 && bold) ? 3 : 4.5;
    const text = n.textContent.trim().slice(0, 30);
    if (ratio < need) out.push(`${text}｜${ratio.toFixed(2)} < ${need}`);
  }
  return { checked, failures: [...new Set(out)] };
}"""


def low_contrast(page: Page) -> list[str]:
    """回傳對比不足的文字；沒有檢查到任何文字時讓測試失敗。"""
    result = page.evaluate(CONTRAST_JS)
    assert result["checked"] > 0, "沒有檢查到任何文字，檢查規則失效"
    return list(result["failures"])


def test_contrast_check_detects_low_contrast(open_page: OpenPage, server_url: str) -> None:
    page = open_page(1440, 900)
    goto(page, f"{server_url}zh/#/")
    page.add_style_tag(content=".card .sum { color: #d0d0d0 !important; }")
    assert any("｜" in f for f in low_contrast(page)), "淺灰字在白底上要被抓到"


def open_search(page: Page) -> None:
    page.fill("#q", "ai")
    expect(page.locator("#qPanel .dd-item").first).to_be_visible()


def open_tag_panel(page: Page) -> None:
    page.click('[data-tagpanel="toggle"]')
    expect(page.locator("#tagPanel")).to_be_visible()


def list_view(page: Page) -> None:
    page.click('[data-view="list"]')
    expect(page.locator("#view ol.rows > li")).to_have_count(10)


def scroll_article(page: Page) -> None:
    page.evaluate("window.scrollTo(0, 600)")
    expect(page.locator(".a-mini")).to_be_visible()


def hover_card(page: Page) -> None:
    page.locator("#view .card").first.hover()


def hover_tag(page: Page) -> None:
    page.locator(".tag-card").first.hover()


Setup = Callable[[Page], None] | None

CASES: list[tuple[str, str, Setup]] = [
    ("list", "#/", None),
    ("list-view", "#/", list_view),
    ("card-hover", "#/", hover_card),
    ("filtered", "#/?tags=ai&rating=rec", open_tag_panel),
    ("search", "#/", open_search),
    ("tags", "#/tags", None),
    ("tags-hover", "#/tags", hover_tag),
    ("article", "#/a/nginx/nginx", None),
    ("article-scrolled", "#/a/nginx/nginx", scroll_article),
    ("archived", "#/a/example-org/legacy-sync", None),
    ("not-found", "#/a/no/such", None),
]


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("site", ["zh", "en"])
@pytest.mark.parametrize(("name", "route", "setup"), CASES, ids=[c[0] for c in CASES])
def test_pages_in_both_languages_and_themes(
    open_page: OpenPage,
    server_url: str,
    site: str,
    scheme: str,
    name: str,
    route: str,
    setup: Setup,
) -> None:
    page = open_page(1440, 900, scheme)
    goto(page, f"{server_url}{site}/{route}")
    if setup:
        setup(page)
    assert page.evaluate("document.documentElement.scrollWidth") <= 1440, "沒有橫向捲軸"
    assert low_contrast(page) == [], f"文字對比不足 {site} {scheme} {name}"


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("site", ["zh", "en"])
def test_states_in_both_languages_and_themes(
    open_page: OpenPage,
    server_url: str,
    trackers: dict[Page, Tracker],
    site: str,
    scheme: str,
) -> None:
    page = open_page(1440, 900, scheme)
    goto(page, f"{server_url}empty-{site}/#/")
    assert low_contrast(page) == [], f"空狀態的文字對比 {site} {scheme}"
    fail_data(page)
    page.goto(f"{server_url}{site}/#/tags")
    page.reload()
    loaded(page)
    expect(page.locator("#view [data-retry]")).to_be_visible()
    assert low_contrast(page) == [], f"讀取失敗的文字對比 {site} {scheme}"
    trackers[page].errors.clear()
    trackers[page].failed.clear()
