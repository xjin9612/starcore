"""瀏覽器測試的共用環境：以 fixture 文章建置網站，在本機起 HTTP server，用 Playwright 開啟。

同一份資料產生 zh-TW 與 en 兩個網站，另外各有一個沒有文章的網站，放在 server 根目錄的
zh/、en/、empty-zh/、empty-en/。
"""

from __future__ import annotations

import os
import re
import threading
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from unittest import mock
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Browser, Page, Route, expect, sync_playwright

from starcore.cli import main

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURES = REPO_ROOT / "tests" / "fixtures"
GITHUB_REPO = "me/starcore"
SITE_URL = "https://me.example/starcore/"
STARSTRATA_URL = "https://starstrata.example/"
# 瀏覽器時鐘固定在示意資料的隔天，「近 30 天新增」不會因日子過去而改變。
NOW = datetime.fromisoformat("2026-11-25T12:00:00+08:00")
# 瀏覽器時區固定，「近 30 天新增」的本地日期不受執行環境影響。
TIMEZONE = "Asia/Taipei"
SITES = ("zh", "en", "empty-zh", "empty-en")


def _config(locale: str) -> str:
    """repo 的 config.toml 換上測試用的網址與介面語言，不受 fork 的設定影響。"""
    text = (REPO_ROOT / "config.toml").read_text(encoding="utf-8")
    text, n = re.subn(r"(?m)^locale = .*$", f'locale = "{locale}"', text)
    assert n == 1
    text, n = re.subn(r'(?m)^url = "https://[^"]*starcore[^"]*"$', f'url = "{SITE_URL}"', text)
    assert n == 1
    text, n = re.subn(
        r'(?m)^url = "https://[^"]*starstrata[^"]*"$', f'url = "{STARSTRATA_URL}"', text
    )
    assert n == 1
    return text


def _build(work: Path, name: str, out: Path) -> None:
    locale = "en" if name.endswith("en") else "zh-TW"
    articles = work / "no-articles" if name.startswith("empty") else FIXTURES / "articles"
    articles.mkdir(exist_ok=True)
    config = work / f"config-{name}.toml"
    config.write_text(_config(locale), encoding="utf-8")
    strata = FIXTURES / "starstrata"
    with mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": GITHUB_REPO}):
        code = main(
            [
                "--config",
                str(config),
                "--articles",
                str(articles),
                "--repo-meta",
                str(FIXTURES / "repo_meta.json"),
                "--tags",
                str(REPO_ROOT / "tags.toml"),
                "site",
                "--out",
                str(out),
                "--web",
                str(REPO_ROOT / "web"),
                "--assets",
                str(REPO_ROOT / "assets"),
                "--starstrata-index",
                str(strata / "search-index.json"),
                "--starstrata-trending",
                str(strata / "trending.json"),
            ]
        )
    assert code == 0


@pytest.fixture(scope="session")
def site_root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    work = tmp_path_factory.mktemp("e2e")
    root = work / "site"
    for name in SITES:
        _build(work, name, root / name)
    return root


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass


@pytest.fixture(scope="session")
def server_url(site_root: Path) -> Iterator[str]:
    handler = partial(_QuietHandler, directory=str(site_root))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            yield b
        finally:
            b.close()


@dataclass
class Tracker:
    """一個分頁的 JS 錯誤、失敗的請求（HTTP 400 以上或連線失敗）與連到本機以外的請求。

    預期會發生的，測試自行清空。
    """

    errors: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    outside: list[str] = field(default_factory=list)


OpenPage = Callable[..., Page]


@pytest.fixture
def trackers() -> dict[Page, Tracker]:
    return {}


@pytest.fixture
def open_page(
    browser: Browser, server_url: str, trackers: dict[Page, Tracker]
) -> Iterator[OpenPage]:
    """開新的 context 與分頁，瀏覽器時鐘固定在 NOW，時區固定在 TIMEZONE。

    測試結束時，每個分頁都不能有 JS 錯誤、失敗的請求，也不能連到本機以外的網址。
    """
    host = urlsplit(server_url).netloc
    contexts = []

    def open_(width: int = 1440, height: int = 900, scheme: str = "light") -> Page:
        context = browser.new_context(
            viewport={"width": width, "height": height},
            color_scheme="dark" if scheme == "dark" else "light",
            timezone_id=TIMEZONE,
        )
        context.set_default_timeout(5000)
        contexts.append(context)
        pg = context.new_page()
        pg.clock.set_fixed_time(NOW)
        t = trackers[pg] = Tracker()
        pg.on("pageerror", lambda e: t.errors.append(str(e)))
        pg.on(
            "console",
            lambda m: (
                t.errors.append(m.text)
                if m.type == "error" and not m.text.startswith("Failed to load resource")
                else None
            ),
        )
        pg.on("response", lambda r: t.failed.append(r.url) if r.status >= 400 else None)
        pg.on("requestfailed", lambda r: t.failed.append(r.url))

        def guard(route: Route) -> None:
            url = route.request.url
            if urlsplit(url).netloc == host:
                route.fallback()
            else:
                t.outside.append(url)
                route.abort()

        pg.route("**/*", guard)
        return pg

    yield open_
    for context in contexts:
        context.close()
    for t in trackers.values():
        assert t.errors == []
        assert t.failed == []
        assert t.outside == []


@pytest.fixture
def page(open_page: OpenPage) -> Page:
    return open_page()


@pytest.fixture(scope="session")
def base_url(server_url: str) -> str:
    return server_url + "zh/"


@pytest.fixture(scope="session")
def base_url_en(server_url: str) -> str:
    return server_url + "en/"


def fail_data(page: Page) -> None:
    """讓 data/*.json 的請求失敗，呈現讀取失敗的狀態。"""
    page.route("**/data/**", lambda route: route.abort())


def hold_data(page: Page) -> list[Route]:
    """讓 data/*.json 的請求一直不回應，呈現載入中的狀態。回傳攔下的請求。"""
    held: list[Route] = []

    def hold(route: Route) -> None:
        held.append(route)

    page.route("**/data/**", hold)
    return held


def patch_json(page: Page, name: str, change: Callable[[Any], Any]) -> None:
    """改寫 data/<name>.json 的內容，用來呈現網站資料以外的狀態。"""

    def handler(route: Route) -> None:
        route.fulfill(json=change(route.fetch().json()))

    page.route(f"**/data/{name}.json", handler)


LOADED_JS = """() => {
  const v = document.querySelector('#view');
  return v.children.length > 0 && !v.hasAttribute('aria-busy');
}"""


def loaded(page: Page) -> None:
    """等目前的頁面畫完（不是骨架）。"""
    page.wait_for_function(LOADED_JS)
    page.wait_for_load_state("networkidle")


KPI_JS = """() => [...document.querySelectorAll('.kpi dd')].map(d => {
  const c = d.cloneNode(true);
  c.querySelectorAll('.sr').forEach(e => e.remove());
  return c.textContent.trim();
})"""


def kpi_values(page: Page) -> list[str]:
    """數字列畫面上看得到的值（不含只給螢幕閱讀器的連結說明）。"""
    expect(page.locator(".kpi dd").first).to_be_visible()
    return list(page.evaluate(KPI_JS))


def cards(page: Page) -> int:
    return page.locator("#view .grid > li").count()


def expect_cards(page: Page, n: int) -> None:
    expect(page.locator("#view .grid > li")).to_have_count(n)


def goto(page: Page, url: str) -> None:
    """開啟網址並等頁面畫完。只改 hash 時不會重新載入，先清空 #view 才分得出新舊頁面。"""
    page.evaluate("document.querySelector('#view')?.replaceChildren()")
    page.goto(url)
    loaded(page)
