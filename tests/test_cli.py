"""命令列（cli.py）的測試。"""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable, Collection
from pathlib import Path
from typing import Any

import pytest

from starcore import repo_meta, starstrata
from starcore.cli import main
from starcore.http import Request, Response
from starcore.repo_meta import GitHubClient

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """在 tmp_path 準備一份 repo 的副本：設定、詞彙、前端、資產與示意文章。"""
    for name in ("config.toml", "tags.toml"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    for name in ("web", "assets"):
        shutil.copytree(ROOT / name, tmp_path / name)
    shutil.copytree(FIXTURES / "articles", tmp_path / "articles")
    shutil.copyfile(FIXTURES / "repo_meta.json", tmp_path / "repo_meta.json")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITHUB_REPOSITORY", "me/starcore")
    return tmp_path


class FakeStarstrata:
    """回應 starstrata 網站的兩個資料檔，內容取自 tests/fixtures/starstrata/。"""

    def __init__(self, status: int = 200) -> None:
        self.status = status
        self.urls: list[str] = []

    def __call__(self, request: Request) -> Response:
        self.urls.append(request.url)
        name = request.url.rsplit("/", 1)[1]
        return Response(self.status, (FIXTURES / "starstrata" / name).read_bytes())


@pytest.fixture(autouse=True)
def fake_starstrata(monkeypatch: pytest.MonkeyPatch) -> FakeStarstrata:
    fake = FakeStarstrata()
    monkeypatch.setattr(starstrata, "urllib_transport", fake)
    return fake


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def test_site_builds_the_whole_site(repo: Path) -> None:
    assert main(["site"]) == 0
    site = repo / "_site"
    names = {"index.html", "app.js", "i18n.js", "style.css", "icon.svg", "social-preview.png"}
    assert names <= {p.name for p in site.iterdir()}
    assert "https://github.com/me/starcore" in (site / "index.html").read_text(encoding="utf-8")
    assert read(site / "data/meta.json")["count"] == 10
    assert (site / "data/articles/nginx/nginx.json").is_file()


def test_site_replaces_previous_build(repo: Path) -> None:
    assert main(["site"]) == 0
    (repo / "_site" / "stale.txt").write_text("x", encoding="utf-8")
    shutil.rmtree(repo / "articles" / "nginx")
    assert main(["site"]) == 0
    assert not (repo / "_site" / "stale.txt").exists()
    assert not (repo / "_site" / "data/articles/nginx").exists()


def test_invalid_articles_fail_with_every_error(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    path = repo / "articles/nginx/nginx.md"
    path.write_text(path.read_text(encoding="utf-8").replace("rating: 必備", "rating: 五星"))
    other = repo / "articles/obra/superpowers.md"
    other.write_text(other.read_text(encoding="utf-8").replace("favorites]", "nope]"))
    assert main(["site"]) == 2
    errors = [r.getMessage() for r in caplog.records if r.levelname == "ERROR"]
    assert len(errors) == 3 and "2 個錯誤" in errors[2]
    assert "nginx.md：rating 只能是" in errors[0] and "沒有這些標籤：nope" in errors[1]
    assert not (repo / "_site").exists()


def test_site_refuses_to_clear_other_directories(repo: Path) -> None:
    (repo / "out").mkdir()
    (repo / "out" / "keep.txt").write_text("x", encoding="utf-8")
    assert main(["site", "--out", "out"]) == 2
    assert (repo / "out" / "keep.txt").exists()


def test_missing_repo_meta_marks_every_article(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    (repo / "repo_meta.json").unlink()
    assert main(["site"]) == 0
    items = read(repo / "_site/data/articles.json")["items"]
    assert all(i["repo_meta"] == {"missing": True} for i in items)
    assert any("找不到 repo_meta.json" in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize("text", ["[", '["a"]', '{"o/n": 1}'])
def test_invalid_repo_meta_fails(repo: Path, text: str) -> None:
    (repo / "repo_meta.json").write_text(text, encoding="utf-8")
    assert main(["site"]) == 2


def test_invalid_config_or_tags_fail(repo: Path) -> None:
    config = repo / "config.toml"
    text = config.read_text(encoding="utf-8")
    config.write_text(text.replace('locale = "zh-TW"', 'locale = "ja"'), encoding="utf-8")
    assert main(["site"]) == 2
    config.write_text(text, encoding="utf-8")
    (repo / "tags.toml").write_text("ratings = []\n", encoding="utf-8")
    assert main(["site"]) == 2


def test_empty_articles_directory_builds_an_empty_site(repo: Path) -> None:
    shutil.rmtree(repo / "articles")
    (repo / "articles").mkdir()
    assert main(["site"]) == 0
    assert read(repo / "_site/data/articles.json") == {"items": []}


def test_repo_files_build(tmp_path: Path) -> None:
    """repo 自己的 articles/、repo_meta.json 與設定能建置成功。"""
    args = ["--config", str(ROOT / "config.toml"), "--articles", str(ROOT / "articles")]
    args += ["--repo-meta", str(ROOT / "repo_meta.json"), "--tags", str(ROOT / "tags.toml")]
    args += ["site", "--out", str(tmp_path / "s"), "--web", str(ROOT / "web")]
    assert main([*args, "--assets", str(ROOT / "assets")]) == 0


class FakeGitHub:
    """依查詢的 owner/name 回應：fail 裡的 repo 回傳 FORBIDDEN，missing 裡的回傳 NOT_FOUND。"""

    def __init__(
        self, *, missing: Collection[str] = frozenset(), fail: Collection[str] = frozenset()
    ) -> None:
        self.missing, self.fail = missing, fail
        self.queried: list[str] = []

    def __call__(self, request: Request) -> Response:
        assert request.body is not None
        variables = json.loads(request.body)["variables"]
        data: dict[str, Any] = {}
        errors = []
        for i in range(len(variables) // 2):
            repo = f"{variables[f'o{i}']}/{variables[f'n{i}']}"
            self.queried.append(repo)
            if repo in self.missing or repo in self.fail:
                data[f"r{i}"] = None
                kind = "NOT_FOUND" if repo in self.missing else "FORBIDDEN"
                errors.append({"type": kind, "path": [f"r{i}"], "message": kind})
            else:
                name = "nginx/nginx-renamed" if repo == "nginx/nginx" else repo
                data[f"r{i}"] = {
                    "nameWithOwner": name,
                    "stargazerCount": 7,
                    "isArchived": False,
                    "pushedAt": "2026-11-25T00:00:00Z",
                    "primaryLanguage": {"name": "C"},
                    "licenseInfo": {"spdxId": "MIT"},
                }
        return Response(200, json.dumps({"data": data, "errors": errors}).encode())


@pytest.fixture
def github(monkeypatch: pytest.MonkeyPatch) -> Callable[..., FakeGitHub]:
    monkeypatch.setenv("GITHUB_TOKEN", "t")

    def install(**kwargs: set[str]) -> FakeGitHub:
        fake = FakeGitHub(**kwargs)
        monkeypatch.setattr(
            repo_meta,
            "GitHubClient",
            lambda token: GitHubClient(token, transport=fake, sleep=lambda _: None),
        )
        return fake

    return install


def test_meta_fetches_every_article(
    repo: Path, github: Callable[..., FakeGitHub], caplog: pytest.LogCaptureFixture
) -> None:
    (repo / "repo_meta.json").write_text('{"gone/repo": {"stars": 1}}', encoding="utf-8")
    fake = github(missing={"example-org/legacy-sync"})
    assert main(["meta"]) == 0
    data = read(repo / "repo_meta.json")
    assert len(fake.queried) == 10 and sorted(data) == sorted(fake.queried)
    assert data["example-org/legacy-sync"]["missing"] is True
    assert data["obra/superpowers"]["stars"] == 7
    assert "nginx/nginx 在 GitHub 的名稱是 nginx/nginx-renamed" in caplog.text
    assert "example-org/legacy-sync：GitHub 查不到這個 repo" in caplog.text


def test_meta_keeps_previous_data_when_a_query_fails(
    repo: Path, github: Callable[..., FakeGitHub]
) -> None:
    github(fail={"obra/superpowers"})
    before = read(repo / "repo_meta.json")["obra/superpowers"]
    assert main(["meta"]) == 1
    data = read(repo / "repo_meta.json")
    assert data["obra/superpowers"] == before and data["nginx/nginx"]["stars"] == 7


def test_meta_only_new(repo: Path, github: Callable[..., FakeGitHub]) -> None:
    meta = read(repo / "repo_meta.json")
    del meta["nginx/nginx"]
    (repo / "repo_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    fake = github()
    assert main(["meta", "--only-new"]) == 0
    assert fake.queried == ["nginx/nginx"]
    data = read(repo / "repo_meta.json")
    assert (
        data["nginx/nginx"]["stars"] == 7 and data["obra/superpowers"] == meta["obra/superpowers"]
    )


def test_meta_requires_token_and_valid_articles(
    repo: Path, github: Callable[..., FakeGitHub], monkeypatch: pytest.MonkeyPatch
) -> None:
    fake = github()
    before = (repo / "repo_meta.json").read_text(encoding="utf-8")
    path = repo / "articles/nginx/nginx.md"
    path.write_text(path.read_text(encoding="utf-8").replace("rating: 必備", "rating: 五星"))
    assert main(["meta"]) == 2
    monkeypatch.setenv("GITHUB_TOKEN", " ")
    assert main(["meta"]) == 2
    assert fake.queried == [] and (repo / "repo_meta.json").read_text(encoding="utf-8") == before


def test_site_marks_starstrata_tracking_and_trending(
    repo: Path, fake_starstrata: FakeStarstrata
) -> None:
    assert main(["site"]) == 0
    items = {i["repo"]: i for i in read(repo / "_site/data/articles.json")["items"]}
    tracked = {r for r, i in items.items() if i["in_starstrata"]}
    assert tracked == set(items) - {"example-org/legacy-sync"}
    assert {r for r, i in items.items() if i["trending"]} == {
        "obra/superpowers",
        "firecrawl/firecrawl",
    }
    base = "https://xjin9612.github.io/starstrata/"
    assert fake_starstrata.urls == [base + "data/search-index.json", base + "data/trending.json"]
    assert read(repo / "_site/data/meta.json")["starstrata_url"] == base


def test_site_builds_when_starstrata_is_offline(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(starstrata, "urllib_transport", FakeStarstrata(status=404))
    assert main(["site"]) == 0
    items = read(repo / "_site/data/articles.json")["items"]
    assert len(items) == 10 and not any(i["in_starstrata"] or i["trending"] for i in items)
    assert caplog.text.count("讀不到 starstrata") == 2


def test_site_reads_local_starstrata_files(repo: Path, fake_starstrata: FakeStarstrata) -> None:
    strata = FIXTURES / "starstrata"
    args = ["--starstrata-index", str(strata / "search-index.json")]
    args += ["--starstrata-trending", str(strata / "trending.json")]
    assert main(["site", *args]) == 0
    assert fake_starstrata.urls == []
    items = read(repo / "_site/data/articles.json")["items"]
    assert sum(i["trending"] for i in items) == 2


def test_site_without_starstrata_url(repo: Path, fake_starstrata: FakeStarstrata) -> None:
    config = repo / "config.toml"
    text = config.read_text(encoding="utf-8")
    config.write_text(text.replace('url = "https://xjin9612.github.io/starstrata/"', 'url = ""'))
    assert main(["site"]) == 0
    assert fake_starstrata.urls == []
    assert read(repo / "_site/data/meta.json")["starstrata_url"] is None
    assert "foot-link" not in (repo / "_site/index.html").read_text(encoding="utf-8").replace(
        "foot-links", ""
    )
