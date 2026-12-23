from __future__ import annotations

import json
import shutil
from collections.abc import Callable, Collection
from pathlib import Path
from typing import Any

import pytest

from starcore import repo_meta, site, starstrata
from starcore.cli import main
from starcore.http import Request, Response
from starcore.repo_meta import GitHubClient
from starcore.site import MARKER
from tests.support import STARSTRATA_URL, write_config

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """在 tmp_path 準備一份 repo 的副本：設定、詞彙、前端、資產與示意文章。"""
    write_config(tmp_path / "config.toml")
    shutil.copyfile(ROOT / "tags.toml", tmp_path / "tags.toml")
    for name in ("web", "assets"):
        shutil.copytree(ROOT / name, tmp_path / name)
    shutil.copytree(FIXTURES / "articles", tmp_path / "articles")
    shutil.copyfile(FIXTURES / "repo_meta.json", tmp_path / "repo_meta.json")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITHUB_REPOSITORY", "me/starcore")
    return tmp_path


class FakeStarstrata:
    """回應 starstrata 網站的資料檔，內容取自 tests/fixtures/starstrata/。"""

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


def snapshot(path: Path) -> dict[str, bytes]:
    return {str(p.relative_to(path)): p.read_bytes() for p in path.rglob("*") if p.is_file()}


def test_invalid_articles_keep_the_previous_site(repo: Path) -> None:
    assert main(["site"]) == 0
    before = snapshot(repo / "_site")
    path = repo / "articles/nginx/nginx.md"
    path.write_text(path.read_text(encoding="utf-8").replace("rating: 必備", "rating: 五星"))
    assert main(["site"]) == 2
    assert snapshot(repo / "_site") == before


@pytest.mark.parametrize(
    "files",
    [["keep.txt"], ["index.html"], ["data/x.json"], ["index.html", "data/x.json", "src/t.txt"]],
)
def test_site_refuses_to_clear_other_directories(
    repo: Path, files: list[str], caplog: pytest.LogCaptureFixture
) -> None:
    for name in files:
        (repo / "out" / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / "out" / name).write_text("x", encoding="utf-8")
    assert main(["site", "--out", "out"]) == 2
    assert sorted(snapshot(repo / "out")) == sorted(files)
    assert "不是 starcore 產生的網站" in caplog.text


def test_site_output_must_be_a_real_directory(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    (repo / "out").write_text("x", encoding="utf-8")
    assert main(["site", "--out", "out"]) == 2
    assert "輸出位置 out 不是目錄" in caplog.text
    (repo / "real").mkdir()
    (repo / "real" / MARKER).touch()
    (repo / "real" / "keep.txt").write_text("y", encoding="utf-8")
    (repo / "link").symlink_to(repo / "real", target_is_directory=True)
    assert main(["site", "--out", "link"]) == 2
    assert "輸出位置 link 不是目錄" in caplog.text
    assert (repo / "out").read_text(encoding="utf-8") == "x"
    assert sorted(p.name for p in (repo / "real").iterdir()) == [MARKER, "keep.txt"]
    assert (repo / "link").is_symlink()


@pytest.mark.parametrize(
    "args",
    [
        ["site", "--out", "web"],
        ["site", "--out", "web/sub"],
        ["site", "--out", "assets"],
        ["site", "--out", "."],
        ["site", "--out", "articles/x"],
    ],
)
def test_site_output_must_not_overlap_inputs(
    repo: Path, args: list[str], caplog: pytest.LogCaptureFixture
) -> None:
    (repo / "web" / MARKER).touch()
    (repo / "assets" / MARKER).touch()
    before = snapshot(repo)
    assert main(args) == 2
    assert "重疊" in caplog.text
    assert snapshot(repo) == before


def test_empty_directory_and_previous_site_are_replaced(repo: Path) -> None:
    (repo / "out").mkdir()
    assert main(["site", "--out", "out"]) == 0
    assert (repo / "out" / MARKER).is_file()
    assert main(["site", "--out", "out"]) == 0
    assert [p.name for p in repo.iterdir() if p.name.startswith(".out-")] == []


def test_site_copies_web_subdirectories(repo: Path) -> None:
    (repo / "web/fonts").mkdir()
    (repo / "web/fonts/a.woff2").write_bytes(b"font")
    (repo / "web/fonts/index.html").write_text("sub", encoding="utf-8")
    assert main(["site"]) == 0
    assert (repo / "_site/fonts/a.woff2").read_bytes() == b"font"
    assert (repo / "_site/fonts/index.html").read_text(encoding="utf-8") == "sub"


def test_failed_build_keeps_the_previous_site(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    assert main(["site"]) == 0
    before = snapshot(repo / "_site")

    def broken(*args: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(site, "write_data", broken)
    assert main(["site"]) == 2
    assert "無法產生網站：disk full" in caplog.text
    assert snapshot(repo / "_site") == before
    assert [p.name for p in repo.iterdir() if p.name.startswith("._site-")] == []


@pytest.mark.parametrize("missing", ["web/index.html", "assets/icon.svg"])
def test_missing_frontend_files_keep_the_previous_site(
    repo: Path, missing: str, caplog: pytest.LogCaptureFixture
) -> None:
    assert main(["site"]) == 0
    before = snapshot(repo / "_site")
    (repo / missing).unlink()
    assert main(["site"]) == 2
    assert f"找不到 {missing}" in caplog.text
    assert snapshot(repo / "_site") == before


@pytest.mark.parametrize("articles", ["missing", "config.toml"])
def test_articles_must_be_a_directory(
    repo: Path, articles: str, caplog: pytest.LogCaptureFixture
) -> None:
    assert main(["site"]) == 0
    before = snapshot(repo / "_site")
    assert main(["--articles", articles, "site"]) == 2
    assert f"{articles} 不是目錄" in caplog.text
    assert snapshot(repo / "_site") == before


def test_missing_repo_meta_marks_every_article(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    (repo / "repo_meta.json").unlink()
    assert main(["site"]) == 0
    items = read(repo / "_site/data/articles.json")["items"]
    assert all(i["repo_meta"] == {"missing": True} for i in items)
    assert any("找不到 repo_meta.json" in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize("text", ["[", '["a"]', '{"o/n": 1}'])
def test_invalid_repo_meta_fails(repo: Path, text: str, caplog: pytest.LogCaptureFixture) -> None:
    (repo / "repo_meta.json").write_text(text, encoding="utf-8")
    assert main(["site"]) == 2
    assert "無法讀取 repo_meta.json" in caplog.text
    assert not (repo / "_site").exists()


def test_invalid_config_fails(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    write_config(repo / "config.toml", locale="ja")
    assert main(["site"]) == 2
    assert "site.locale: 無效的值 'ja'" in caplog.text
    assert not (repo / "_site").exists()


def test_invalid_tags_fail(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    (repo / "tags.toml").write_text("ratings = []\n", encoding="utf-8")
    assert main(["site"]) == 2
    assert "ratings 必須是非空的表格陣列" in caplog.text
    assert not (repo / "_site").exists()


def test_empty_articles_directory_builds_an_empty_site(repo: Path) -> None:
    shutil.rmtree(repo / "articles")
    (repo / "articles").mkdir()
    assert main(["site"]) == 0
    assert read(repo / "_site/data/articles.json") == {"items": []}


def test_repo_files_build(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """repo 自己的 articles/、repo_meta.json 與設定能建置成功。"""
    monkeypatch.setenv("GITHUB_REPOSITORY", "me/starcore")
    args = ["--config", str(ROOT / "config.toml"), "--articles", str(ROOT / "articles")]
    args += ["--repo-meta", str(ROOT / "repo_meta.json"), "--tags", str(ROOT / "tags.toml")]
    args += ["site", "--out", str(tmp_path / "s"), "--web", str(ROOT / "web")]
    assert main([*args, "--assets", str(ROOT / "assets")]) == 0
    count = len(list((ROOT / "articles").rglob("*.md")))
    assert read(tmp_path / "s/data/meta.json")["count"] == count
    # 真正的 index.html 引用的 css、js 都帶上內容 hash
    page = (tmp_path / "s/index.html").read_text(encoding="utf-8")
    for name in ("style.css", "i18n.js", "app.js"):
        assert f'"{name}?v=' in page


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
                    "pushedAt": "2026-11-25T20:00:00Z",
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
    gone = {"missing": True, "fetched_at": "2026-11-24T00:00:00+00:00"}
    (repo / "repo_meta.json").write_text(json.dumps({"gone/repo": gone}), encoding="utf-8")
    fake = github(missing={"example-org/legacy-sync"})
    assert main(["meta"]) == 0
    data = read(repo / "repo_meta.json")
    assert len(fake.queried) == 10 and sorted(data) == sorted(fake.queried)
    assert data["example-org/legacy-sync"]["missing"] is True
    assert data["obra/superpowers"]["stars"] == 7
    # 20:00Z 是 Asia/Taipei（site.timezone）的隔天。
    assert data["obra/superpowers"]["pushed_at"] == "2026-11-26"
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


@pytest.mark.parametrize("token", [None, " "])
def test_meta_requires_token(
    repo: Path,
    github: Callable[..., FakeGitHub],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    token: str | None,
) -> None:
    fake = github()
    if token is None:
        monkeypatch.delenv("GITHUB_TOKEN")
    else:
        monkeypatch.setenv("GITHUB_TOKEN", token)
    before = (repo / "repo_meta.json").read_text(encoding="utf-8")
    assert main(["meta"]) == 2
    assert "缺少環境變數 GITHUB_TOKEN" in caplog.text
    assert fake.queried == [] and (repo / "repo_meta.json").read_text(encoding="utf-8") == before


def test_meta_requires_valid_articles(
    repo: Path, github: Callable[..., FakeGitHub], caplog: pytest.LogCaptureFixture
) -> None:
    fake = github()
    before = (repo / "repo_meta.json").read_text(encoding="utf-8")
    path = repo / "articles/nginx/nginx.md"
    path.write_text(path.read_text(encoding="utf-8").replace("rating: 必備", "rating: 五星"))
    assert main(["meta"]) == 2
    assert "nginx.md：rating 只能是" in caplog.text
    assert fake.queried == [] and (repo / "repo_meta.json").read_text(encoding="utf-8") == before


def test_meta_write_failure_is_a_usage_error(
    repo: Path,
    github: Callable[..., FakeGitHub],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    github()
    before = (repo / "repo_meta.json").read_text(encoding="utf-8")

    def broken(*args: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(repo_meta, "save", broken)
    assert main(["meta"]) == 2
    assert "無法寫入 repo_meta.json：disk full" in caplog.text
    assert (repo / "repo_meta.json").read_text(encoding="utf-8") == before


def test_meta_with_invalid_repo_meta_changes_nothing(
    repo: Path, github: Callable[..., FakeGitHub], caplog: pytest.LogCaptureFixture
) -> None:
    fake = github()
    (repo / "repo_meta.json").write_text('{"o/n": {"stars": "x"}}', encoding="utf-8")
    assert main(["meta"]) == 2
    assert "無法讀取 repo_meta.json" in caplog.text
    assert fake.queried == []
    assert (repo / "repo_meta.json").read_text(encoding="utf-8") == '{"o/n": {"stars": "x"}}'


def test_site_marks_starstrata_tracking_and_trending(
    repo: Path, fake_starstrata: FakeStarstrata
) -> None:
    assert main(["site"]) == 0
    items = {i["repo"]: i for i in read(repo / "_site/data/articles.json")["items"]}
    tracked = {r for r, i in items.items() if i["starstrata_repo"]}
    assert tracked == set(items) - {"example-org/legacy-sync"}
    assert {r for r, i in items.items() if i["trending"]} == {
        "obra/superpowers",
        "firecrawl/firecrawl",
    }
    base = STARSTRATA_URL
    names = ("search-index", "trending", "meta")
    assert fake_starstrata.urls == [f"{base}data/{name}.json" for name in names]
    meta = read(repo / "_site/data/meta.json")
    assert (meta["starstrata_url"], meta["trending_date"]) == (base, "2026-11-25")


def test_site_builds_when_starstrata_is_offline(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setattr(starstrata, "urllib_transport", FakeStarstrata(status=404))
    assert main(["site"]) == 0
    items = read(repo / "_site/data/articles.json")["items"]
    assert len(items) == 10 and not any(i["starstrata_repo"] or i["trending"] for i in items)
    assert caplog.text.count("讀不到 starstrata") == 3


def test_site_reads_local_starstrata_files(repo: Path, fake_starstrata: FakeStarstrata) -> None:
    strata = FIXTURES / "starstrata"
    args = ["--starstrata-index", str(strata / "search-index.json")]
    args += ["--starstrata-trending", str(strata / "trending.json")]
    assert main(["site", *args]) == 0
    assert fake_starstrata.urls == []
    items = read(repo / "_site/data/articles.json")["items"]
    assert sum(i["trending"] for i in items) == 2


def test_starstrata_matching_ignores_case(repo: Path) -> None:
    (repo / "index.json").write_text('[["TOEVERYTHING/affine", "TypeScript", 1]]', encoding="utf-8")
    trending = {"daily": {"all": [{"full_name": "toeverything/affine"}]}}
    (repo / "trending.json").write_text(json.dumps(trending), encoding="utf-8")
    args = ["--starstrata-index", "index.json", "--starstrata-trending", "trending.json"]
    assert main(["site", *args]) == 0
    items = {i["repo"]: i for i in read(repo / "_site/data/articles.json")["items"]}
    assert {r for r, i in items.items() if i["trending"]} == {"toeverything/AFFiNE"}
    assert {r: i["starstrata_repo"] for r, i in items.items() if i["starstrata_repo"]} == {
        "toeverything/AFFiNE": "TOEVERYTHING/affine"
    }


def test_site_without_starstrata_url(repo: Path, fake_starstrata: FakeStarstrata) -> None:
    write_config(repo / "config.toml", starstrata_url="")
    assert main(["site"]) == 0
    assert fake_starstrata.urls == []
    assert read(repo / "_site/data/meta.json")["starstrata_url"] is None
    html = (repo / "_site/index.html").read_text(encoding="utf-8")
    assert "starstrata.example" not in html and "starfault.example" in html
