"""新文章通知：找出一次 push 新增的文章，組成 Telegram 訊息。"""

from __future__ import annotations

import html
import re
import subprocess
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import quote

from starcore.articles import Article
from starcore.vocab import Vocab

# push 建立新分支時，GitHub 的 event.before 是全為 0 的 SHA。
_ZERO_SHA = re.compile(r"0+")
_ARTICLE_PATH = re.compile(r"articles/([^/]+)/([^/]+)\.md")

HEADINGS = {"zh-TW": "新收藏：{title}（{rating}）", "en": "New pick: {title} ({rating})"}


class NoBaseError(Exception):
    """沒有可比較的前一個 commit（新分支、force push 後找不到）。"""


class GitError(Exception):
    """repo_dir 不是 git repo、找不到 after，或 git 指令失敗。"""


def _git(repo_dir: Path, *args: str) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_dir), *args], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError) as e:
        detail = e.stderr.strip() if isinstance(e, subprocess.CalledProcessError) else e
        raise GitError(f"git {args[0]} 失敗：{detail}") from None
    return result.stdout


def _has_commit(repo_dir: Path, sha: str) -> bool:
    try:
        _git(repo_dir, "cat-file", "-e", f"{sha}^{{commit}}")
    except GitError:
        return False
    return True


def _repo(path: str) -> str | None:
    m = _ARTICLE_PATH.fullmatch(path)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def added_articles(repo_dir: Path, before: str, after: str) -> list[str]:
    """before..after 之間新增的 articles/<owner>/<name>.md，回傳 owner/name。

    不算新增：修改既有文章、git 判斷為改名或搬移的文章（相似度 50% 以上）、
    before 已有同一個 repo（不分大小寫）的文章。
    """
    _git(repo_dir, "rev-parse", "--git-dir")
    if not _has_commit(repo_dir, after):
        raise GitError(f"找不到 commit {after}")
    if not before or _ZERO_SHA.fullmatch(before):
        raise NoBaseError(f"沒有前一個 commit（{before or '空白'}）")
    if not _has_commit(repo_dir, before):
        raise NoBaseError(f"找不到 commit {before}")
    pathspec = ["--", "articles"]
    existing = {
        repo.lower()
        for path in _git(repo_dir, "ls-tree", "-r", "--name-only", before, *pathspec).splitlines()
        if (repo := _repo(path))
    }
    diff = _git(
        repo_dir, "diff", "--name-status", "--no-color", "--find-renames", before, after, *pathspec
    )
    repos = []
    for line in diff.splitlines():
        status, _, path = line.partition("\t")
        repo = _repo(path) if status == "A" else None
        if repo and repo.lower() not in existing:
            repos.append(repo)
    return sorted(repos)


def article_url(site_url: str, repo: str) -> str:
    """與 web/app.js 的 articleHref 一致：#/a/<owner>/<name>，各段 URL 編碼。"""
    return site_url + "#/a/" + "/".join(quote(part, safe="") for part in repo.split("/"))


def hashtag(tag: str) -> str:
    """Telegram 的 hashtag 遇到 - 就結束，所以換成 _（self-hosted → #self_hosted）。"""
    return "#" + tag.replace("-", "_")


def message(article: Article, vocab: Vocab, locale: str, site_url: str) -> str:
    """HTML parse mode 的訊息。site_url 是空字串時不附文章網址。"""
    rating = next(r for r in vocab.ratings if r.key == article.rating)
    name = rating.label_en if locale == "en" else rating.label
    lines = [
        html.escape(HEADINGS[locale].format(title=article.title, rating=name)),
        html.escape(article.summary),
        html.escape(" ".join(hashtag(t) for t in article.tags)),
    ]
    if site_url:
        lines.append(html.escape(article_url(site_url, article.repo)))
    return "\n".join(lines)


def new_article_messages(
    repos: Sequence[str], articles: Sequence[Article], vocab: Vocab, locale: str, site_url: str
) -> tuple[list[tuple[str, str]], list[str]]:
    """回傳 ([(repo, 訊息)], 找不到文章的 repo)。一篇文章一則訊息。"""
    by_repo = {a.repo: a for a in articles}
    messages = [(r, message(by_repo[r], vocab, locale, site_url)) for r in repos if r in by_repo]
    return messages, [r for r in repos if r not in by_repo]
