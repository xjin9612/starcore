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


def added_articles(repo_dir: Path, before: str, after: str) -> list[str]:
    """before..after 之間新增的 articles/<owner>/<name>.md，回傳 owner/name。

    改名或搬移的文章不算新增（偵測 rename）；修改既有文章也不算。
    """
    if not before or _ZERO_SHA.fullmatch(before):
        raise NoBaseError(f"沒有前一個 commit（{before or '空白'}）")
    git = ["git", "-C", str(repo_dir)]
    for sha in (before, after):
        found = subprocess.run([*git, "cat-file", "-e", f"{sha}^{{commit}}"], capture_output=True)
        if found.returncode != 0:
            raise NoBaseError(f"找不到 commit {sha}")
    out = subprocess.run(
        [
            *git,
            "diff",
            "--name-only",
            "--no-color",
            "--find-renames",
            "--diff-filter=A",
            before,
            after,
            "--",
            ":(glob)articles/*/*.md",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    repos = []
    for line in out.splitlines():
        m = _ARTICLE_PATH.fullmatch(line)
        if m:
            repos.append(f"{m.group(1)}/{m.group(2)}")
    return sorted(repos)


def article_url(site_url: str, repo: str) -> str:
    """與 web/app.js 的 articleHref 一致：#/a/<owner>/<name>，各段 URL 編碼。"""
    return site_url + "#/a/" + "/".join(quote(part, safe="") for part in repo.split("/"))


def message(article: Article, vocab: Vocab, locale: str, site_url: str) -> str:
    """HTML parse mode 的訊息。site_url 是空字串時不附文章網址。"""
    rating = next(r for r in vocab.ratings if r.key == article.rating)
    name = rating.label_en if locale == "en" else rating.label
    lines = [
        html.escape(HEADINGS[locale].format(title=article.title, rating=name)),
        html.escape(article.summary),
        " ".join(f"#{t}" for t in article.tags),
    ]
    if site_url:
        lines.append(html.escape(article_url(site_url, article.repo)))
    return "\n".join(lines)


def new_article_messages(
    repos: Sequence[str], articles: Sequence[Article], vocab: Vocab, locale: str, site_url: str
) -> tuple[list[str], list[str]]:
    """回傳 (訊息, 找不到文章的 repo)。一篇文章一則訊息。"""
    by_repo = {a.repo: a for a in articles}
    messages = [message(by_repo[r], vocab, locale, site_url) for r in repos if r in by_repo]
    return messages, [r for r in repos if r not in by_repo]
