"""命令列（cli.py）的測試。"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from starcore.cli import main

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
    args += ["--repo-meta", str(ROOT / "repo_meta.json"), "site", "--out", str(tmp_path / "s")]
    args += ["--tags", str(ROOT / "tags.toml"), "--web", str(ROOT / "web")]
    assert main([*args, "--assets", str(ROOT / "assets")]) == 0
