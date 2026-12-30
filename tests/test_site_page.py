"""site_page.py 的測試。"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from starcore.config import Config
from starcore.site_page import detect_repo, fill_index, version_assets

ROOT = Path(__file__).resolve().parent.parent
CFG = Config(
    "en", "UTC", "https://me.example/site/", "https://s.example/strata/", "https://f.example/fault/"
)


def index() -> str:
    return (ROOT / "web" / "index.html").read_text(encoding="utf-8")


def test_fill_index() -> None:
    html = fill_index(index(), CFG, "me/site")
    assert '<html lang="en">' in html and "<!-- site:" not in html and "__" not in html
    assert '<meta property="og:url" content="https://me.example/site/">' in html
    assert '<meta property="og:image" content="https://me.example/site/social-preview.png">' in html
    assert 'content="starcore: GitHub projects worth keeping' in html
    assert 'href="https://github.com/me/site"' in html and "<span>me/site</span>" in html
    assert 'href="https://s.example/strata/"' in html and 'href="https://f.example/fault/"' in html
    assert '<span class="fam-btn is-current" aria-current="page">' in html


def test_fill_index_without_urls_or_repo() -> None:
    html = fill_index(index(), Config("zh-TW", "UTC", "", ""), None)
    assert '<html lang="zh-Hant">' in html and "og:url" not in html and "og:image" not in html
    assert "family/starstrata.svg" not in html and "family/starfault.svg" not in html
    assert "__" not in html
    assert "fam-btn is-current" in html, "目前這站一律列出"
    assert "值得收藏的 GitHub 項目" in html


def test_site_url_is_escaped() -> None:
    html = fill_index(index(), Config("en", "UTC", "https://me.example/a&b/", ""), None)
    assert '<meta property="og:url" content="https://me.example/a&amp;b/">' in html
    assert 'content="https://me.example/a&amp;b/social-preview.png"' in html


def test_repo_name_is_escaped() -> None:
    block = (
        '<!-- site:repo-link --><a href="__REPO_URL__">__REPO_NAME__</a><!-- /site:repo-link -->'
    )
    html = fill_index(block, CFG, 'a"b/c')
    assert html == '<a href="https://github.com/a&quot;b/c">a&quot;b/c</a>'


def test_detect_repo_from_environment_or_remote(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    assert detect_repo({"GITHUB_REPOSITORY": "o/n"}, tmp_path) == "o/n"
    assert detect_repo({}, tmp_path) is None
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    assert detect_repo({"GITHUB_REPOSITORY": "bad"}, tmp_path) is None
    git = ["git", "-C", str(tmp_path), "remote", "add", "origin"]
    subprocess.run([*git, "git@github.com:me/star.core.git"], check=True)
    assert detect_repo({}, tmp_path) == "me/star.core"
    subprocess.run(
        ["git", "-C", str(tmp_path), "remote", "set-url", "origin", "https://gitlab.com/a/b"],
        check=True,
    )
    assert detect_repo({}, tmp_path) is None


@pytest.mark.parametrize(
    ("remote", "repo"),
    [
        ("git@github.com:o/n.git", "o/n"),
        ("https://github.com/o/n", "o/n"),
        ("https://github.com/o/n.git/", "o/n"),
        ("ssh://git@github.com/o/n.git", "o/n"),
        ("https://notgithub.com/a/b", None),
        ("https://gitlab.com/x/github.com/a/b", None),
        ("git@gitlab.com:x/github.com/a/b", None),
    ],
)
def test_detect_repo_requires_github_host(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, remote: str, repo: str | None
) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "remote", "add", "origin", remote], check=True)
    assert detect_repo({}, tmp_path) == repo


def test_version_assets_follow_file_content(tmp_path: Path) -> None:
    page = (
        '<link rel="stylesheet" href="shared/base.css">\n'
        '<link rel="stylesheet" href="style.css">\n<link rel="icon" href="icon.svg">\n'
        '<script src="shared/shell.js"></script>\n'
        '<script src="app.js"></script>\n<script src="gone.js"></script>'
    )
    (tmp_path / "shared").mkdir()
    (tmp_path / "shared" / "base.css").write_text("base", encoding="utf-8")
    (tmp_path / "shared" / "shell.js").write_text("shell", encoding="utf-8")
    (tmp_path / "style.css").write_text("a", encoding="utf-8")
    (tmp_path / "app.js").write_text("b", encoding="utf-8")
    first = version_assets(page, tmp_path)
    assert '<link rel="stylesheet" href="shared/base.css?v=' in first
    assert '<script src="shared/shell.js?v=' in first
    assert '<link rel="stylesheet" href="style.css?v=' in first
    assert '<script src="app.js?v=' in first
    # 不是 css、js，或檔案不存在的維持原樣
    assert 'href="icon.svg"' in first and 'src="gone.js"' in first
    (tmp_path / "app.js").write_text("c", encoding="utf-8")
    second = version_assets(page, tmp_path)
    assert second.split("app.js?v=")[1][:10] != first.split("app.js?v=")[1][:10]
    assert second.split("style.css?v=")[1][:10] == first.split("style.css?v=")[1][:10]
