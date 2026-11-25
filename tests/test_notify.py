"""新文章通知（notify.py 與 starcore notify）的測試。"""

from __future__ import annotations

import json
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from starcore import telegram
from starcore.articles import load_articles
from starcore.cli import main
from starcore.http import Response
from starcore.notify import NoBaseError, added_articles, article_url, message
from starcore.vocab import load_vocab
from tests.test_http import Fake

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
SITE = "https://me.example/starcore/"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    ).stdout.strip()


def commit(repo: Path, message: str) -> str:
    """以 plumbing 指令建立 commit，不受使用者的 git hook 與設定影響。"""
    git(repo, "add", "-A")
    tree = git(repo, "write-tree")
    parent = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "-q", "--verify", "HEAD"],
        capture_output=True,
        text=True,
    ).stdout.strip()
    ident = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
    sha = git(repo, *ident, "commit-tree", tree, *(["-p", parent] if parent else []), "-m", message)
    git(repo, "update-ref", "HEAD", sha)
    return sha


def copy_article(repo: Path, name: str) -> Path:
    dest = repo / "articles" / f"{name}.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(FIXTURES / "articles" / f"{name}.md", dest)
    return dest


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """一個 git repo，第一個 commit 有兩篇文章。"""
    for name in ("config.toml", "tags.toml"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    git(tmp_path, "init", "-q", "-b", "main")
    copy_article(tmp_path, "nginx/nginx")
    copy_article(tmp_path, "obra/superpowers")
    commit(tmp_path, "first")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_added_articles_ignore_modified_renamed_and_other_files(repo: Path) -> None:
    before = git(repo, "rev-parse", "HEAD")
    copy_article(repo, "firecrawl/firecrawl")
    copy_article(repo, "HKUDS/CLI-Anything")
    nginx = repo / "articles/nginx/nginx.md"
    nginx.write_text(nginx.read_text(encoding="utf-8").replace("負載平衡器", "負載平衡"))
    (repo / "articles/obra-new").mkdir()
    old = repo / "articles/obra/superpowers.md"
    text = old.read_text(encoding="utf-8").replace(
        "repo: obra/superpowers", "repo: obra-new/superpowers"
    )
    (repo / "articles/obra-new/superpowers.md").write_text(text, encoding="utf-8")
    old.unlink()
    (repo / "articles/README.md").write_text("x", encoding="utf-8")
    (repo / "notes.md").write_text("x", encoding="utf-8")
    middle = commit(repo, "second")
    copy_article(repo, "nginx/nginx").write_text("後來又改", encoding="utf-8")
    after = commit(repo, "third")
    assert added_articles(repo, before, after) == ["HKUDS/CLI-Anything", "firecrawl/firecrawl"]
    assert added_articles(repo, middle, after) == []


@pytest.mark.parametrize("before", ["", "0" * 40, "1234567890abcdef1234567890abcdef12345678"])
def test_no_base_commit(repo: Path, before: str) -> None:
    with pytest.raises(NoBaseError):
        added_articles(repo, before, "HEAD")


def test_message_formats() -> None:
    vocab = load_vocab(ROOT / "tags.toml")
    articles, _ = load_articles(FIXTURES / "articles", vocab)
    nginx = next(a for a in articles if a.repo == "nginx/nginx")
    assert message(nginx, vocab, "zh-TW", SITE) == (
        "新收藏：NGINX（必備）\n"
        "高效能的 web server、反向代理與負載平衡器\n"
        "#cpp #backend #devops #stable #production\n"
        "https://me.example/starcore/#/a/nginx/nginx"
    )
    assert message(nginx, vocab, "en", "").splitlines() == [
        "New pick: NGINX (Must-have)",
        "高效能的 web server、反向代理與負載平衡器",
        "#cpp #backend #devops #stable #production",
    ]
    risky = nginx.__class__(**{**nginx.__dict__, "title": "<b>&", "summary": "a<b"})
    assert message(risky, vocab, "zh-TW", "").splitlines()[:2] == [
        "新收藏：&lt;b&gt;&amp;（必備）",
        "a&lt;b",
    ]


def test_article_url_matches_frontend_route() -> None:
    assert article_url(SITE, "o.x/n_a-me") == SITE + "#/a/o.x/n_a-me"


Install = Callable[..., Fake]


@pytest.fixture
def bot(monkeypatch: pytest.MonkeyPatch) -> Install:
    """設定 Telegram 環境變數，回傳安裝假 transport 的函式。"""
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:abc")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "-100")
    monkeypatch.setenv("TELEGRAM_THREAD_ID", "5")

    def install(*replies: Response) -> Fake:
        fake = Fake(*replies)
        monkeypatch.setattr(telegram, "urllib_transport", fake)
        return fake

    return install


def sent(fake: Fake) -> list[dict[str, object]]:
    return [json.loads(r.body or b"") for r in fake.requests]


def test_one_message_per_new_article(repo: Path, bot: Install) -> None:
    before = git(repo, "rev-parse", "HEAD")
    copy_article(repo, "firecrawl/firecrawl")
    after = commit(repo, "add")
    fake = bot(Response(200, b"{}"))
    assert main(["notify", "--before", before, "--after", after]) == 0
    [body] = sent(fake)
    assert body["chat_id"] == "-100" and body["message_thread_id"] == 5
    assert body["text"] == (
        "新收藏：Firecrawl（推薦）\n"
        "一個 API 搜尋、爬取並轉成 LLM 可用格式的網頁資料服務\n"
        "#typescript #api #ai #self-hosted #stable\n"
        "https://xjin9612.github.io/starcore/#/a/firecrawl/firecrawl"
    )


def test_modified_articles_are_not_announced(repo: Path, bot: Install) -> None:
    before = git(repo, "rev-parse", "HEAD")
    path = repo / "articles/nginx/nginx.md"
    path.write_text(path.read_text(encoding="utf-8").replace("負載平衡器", "負載平衡"))
    after = commit(repo, "edit")
    fake = bot()
    assert main(["notify", "--before", before, "--after", after]) == 0
    assert fake.requests == []


def test_skipped_without_secrets(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    before = git(repo, "rev-parse", "HEAD")
    copy_article(repo, "firecrawl/firecrawl")
    after = commit(repo, "add")
    for name in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "-100")
    assert main(["notify", "--before", before, "--after", after]) == 0
    assert "略過通知" in caplog.text


def test_without_thread_id_posts_to_general(
    repo: Path, bot: Install, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = git(repo, "rev-parse", "HEAD")
    copy_article(repo, "firecrawl/firecrawl")
    after = commit(repo, "add")
    monkeypatch.setenv("TELEGRAM_THREAD_ID", " ")
    fake = bot(Response(200, b"{}"))
    assert main(["notify", "--before", before, "--after", after]) == 0
    assert "message_thread_id" not in sent(fake)[0]


def test_invalid_thread_id_fails_without_sending(
    repo: Path, bot: Install, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = git(repo, "rev-parse", "HEAD")
    copy_article(repo, "firecrawl/firecrawl")
    after = commit(repo, "add")
    monkeypatch.setenv("TELEGRAM_THREAD_ID", "general")
    fake = bot()
    assert main(["notify", "--before", before, "--after", after]) == 2
    assert fake.requests == []


def test_new_branch_push_is_skipped(repo: Path, bot: Install) -> None:
    fake = bot()
    assert main(["notify", "--before", "0" * 40, "--after", "HEAD"]) == 0
    assert fake.requests == []


def test_send_failure_exits_1(repo: Path, bot: Install, caplog: pytest.LogCaptureFixture) -> None:
    before = git(repo, "rev-parse", "HEAD")
    copy_article(repo, "firecrawl/firecrawl")
    copy_article(repo, "toeverything/AFFiNE")
    after = commit(repo, "add")
    fake = bot(Response(200, b"{}"), Response(400, b'{"description": "chat not found"}'))
    assert main(["notify", "--before", before, "--after", after]) == 1
    assert len(fake.requests) == 2 and "已發送 1 則，共 2 則" in caplog.text
    assert "123:abc" not in caplog.text
