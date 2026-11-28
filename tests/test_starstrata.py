"""starstrata.py 的測試。資料格式依 starstrata 網站實際發布的檔案。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from starcore.http import Request, Response, TransportError
from starcore.starstrata import FormatError, Starstrata, load, parse_index, parse_trending

BASE = "https://strata.example/"


def item(full_name: str) -> dict[str, Any]:
    """starstrata trending.json 的一筆，欄位與實際發布的檔案相同。"""
    return {
        "rank": 1,
        "full_name": full_name,
        "language": "Python",
        "period_stars": 1644,
        "stargazers": 22601,
        "description": "d",
        "description_tr": None,
        "tr_native": False,
        "created_at": "2026-05-05",
        "is_new": False,
        "is_hot": False,
        "spark": [None, 1223, 1163],
        "has_note": False,
        "prev_rank": 1,
    }


INDEX = [["obra/superpowers", "Shell", 325783], ["NGINX/nginx", None, 1]]
TRENDING = {
    "daily": {"all": [item("A/One")], "rust": []},
    "weekly": {"all": [], "go": [item("b/two")]},
    "monthly": {"all": [item("c/three")]},
}


def test_parse_real_shapes() -> None:
    assert parse_index(INDEX) == {"obra/superpowers", "nginx/nginx"}
    assert parse_trending(TRENDING) == {"a/one", "b/two", "c/three"}
    assert parse_trending({}) == frozenset() and parse_index([]) == frozenset()


@pytest.mark.parametrize("data", [{}, [{"full_name": "a/b"}], [[]], [[1, "x"]], [["a/b"], "c/d"]])
def test_index_format_changes(data: Any) -> None:
    with pytest.raises(FormatError):
        parse_index(data)


@pytest.mark.parametrize(
    "data",
    [[], {"daily": []}, {"daily": {"all": {}}}, {"daily": {"all": [{"name": "a/b"}]}}],
)
def test_trending_format_changes(data: Any) -> None:
    with pytest.raises(FormatError):
        parse_trending(data)


class Site:
    """starstrata 網站；responses 依檔名給回應，值是 TransportError 時丟出。"""

    def __init__(self, **responses: Response | TransportError) -> None:
        self.responses = responses
        self.urls: list[str] = []

    def __call__(self, request: Request) -> Response:
        self.urls.append(request.url)
        reply = self.responses[
            request.url.rsplit("/", 1)[1].replace("-", "_").removesuffix(".json")
        ]
        if isinstance(reply, TransportError):
            raise reply
        return reply


def ok(data: Any) -> Response:
    return Response(200, json.dumps(data).encode())


def test_load_from_site() -> None:
    site = Site(search_index=ok(INDEX), trending=ok(TRENDING))
    assert load(BASE, transport=site) == Starstrata(
        frozenset({"obra/superpowers", "nginx/nginx"}), frozenset({"a/one", "b/two", "c/three"})
    )
    assert site.urls == [BASE + "data/search-index.json", BASE + "data/trending.json"]


@pytest.mark.parametrize(
    "failure",
    [Response(404, b"Not Found"), Response(200, b"<html>"), ok({"x": 1}), TransportError("x")],
)
def test_each_file_falls_back_to_empty(
    failure: Response | TransportError, caplog: pytest.LogCaptureFixture
) -> None:
    site = Site(search_index=failure, trending=ok(TRENDING))
    result = load(BASE, transport=site, sleep=lambda _: None)
    assert result.tracked == frozenset() and result.trending == {"a/one", "b/two", "c/three"}
    assert "讀不到 starstrata 的 https://strata.example/data/search-index.json" in caplog.text
    site = Site(search_index=ok(INDEX), trending=failure)
    result = load(BASE, transport=site, sleep=lambda _: None)
    assert result.tracked and result.trending == frozenset()


def test_local_files_take_precedence(tmp_path: Path) -> None:
    (tmp_path / "i.json").write_text(json.dumps(INDEX), encoding="utf-8")
    (tmp_path / "t.json").write_text("{", encoding="utf-8")
    site = Site()
    result = load(
        BASE, index_file=tmp_path / "i.json", trending_file=tmp_path / "t.json", transport=site
    )
    assert result.tracked and result.trending == frozenset() and site.urls == []
    local = load("", index_file=tmp_path / "i.json", transport=site)
    assert local == Starstrata(frozenset({"obra/superpowers", "nginx/nginx"}), frozenset())
    assert site.urls == []
    missing = load("", index_file=tmp_path / "none.json", transport=site)
    assert missing == Starstrata(frozenset(), frozenset())


def test_no_url_reads_nothing() -> None:
    site = Site()
    assert load("", transport=site) == Starstrata(frozenset(), frozenset()) and site.urls == []
