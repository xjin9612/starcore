"""產生網站時填入 index.html：語言、說明、分享標籤、頁尾連結，以及 css、js 的版本參數。

web/index.html 用 HTML 註解標出要填入的位置，未經 starcore site 處理時仍是合法的頁面。
"""

from __future__ import annotations

import hashlib
import html
import re
import subprocess
from collections.abc import Mapping
from pathlib import Path

from starcore.config import Config

META_MARK = "<!-- site:meta -->"
REPO_START, REPO_END = "<!-- site:repo-link -->", "<!-- /site:repo-link -->"
STARSTRATA_START, STARSTRATA_END = "<!-- site:starstrata-link -->", "<!-- /site:starstrata-link -->"
STARFAULT_START, STARFAULT_END = "<!-- site:starfault-link -->", "<!-- /site:starfault-link -->"
REPO_URL_TOKEN = "__REPO_URL__"
REPO_NAME_TOKEN = "__REPO_NAME__"
STARSTRATA_URL_TOKEN = "__STARSTRATA_URL__"
STARFAULT_URL_TOKEN = "__STARFAULT_URL__"
SOCIAL_PREVIEW = "social-preview.png"

HTML_LANG = {"zh-TW": "zh-Hant", "en": "en"}
DESCRIPTIONS = {
    "zh-TW": "starcore：值得收藏的 GitHub 項目，附評測、推薦程度與標籤。",
    "en": "starcore: GitHub projects worth keeping, with reviews, ratings and tags.",
}

# index.html 引用的本地 css、js（含 shared/ 等子目錄，不含上層路徑）
_ASSET = re.compile(
    r'(?P<attr>src|href)="(?P<name>(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:css|js))"'
)
_REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
# 主機必須正好是 github.com：https://github.com/o/n、git@github.com:o/n.git、ssh://git@github.com/o/n。
_REMOTE = re.compile(
    r"(?:[a-z][a-z0-9+.-]*://)?(?:[^@/]+@)?github\.com[:/]"
    r"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?"
)


def detect_repo(environ: Mapping[str, str], cwd: Path) -> str | None:
    """網站所屬的 GitHub repo（owner/name）。

    依序取 GITHUB_REPOSITORY 環境變數（GitHub Actions 提供）與 git 的 origin remote；
    都取不到或不是 GitHub 時回傳 None。
    """
    env = environ.get("GITHUB_REPOSITORY", "")
    if _REPO.fullmatch(env):
        return env
    try:
        remote = subprocess.run(
            ["git", "-C", str(cwd), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        ).stdout.strip()
    except OSError, subprocess.SubprocessError:
        return None
    match = _REMOTE.fullmatch(remote)
    return match.group(1) if match else None


def _meta_tags(cfg: Config) -> str:
    description = html.escape(DESCRIPTIONS[cfg.locale])
    tags = [
        f'<meta name="description" content="{description}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:title" content="starcore">',
        f'<meta property="og:description" content="{description}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ]
    if cfg.site_url:
        tags += [
            f'<meta property="og:url" content="{html.escape(cfg.site_url)}">',
            f'<meta property="og:image" content="{html.escape(cfg.site_url + SOCIAL_PREVIEW)}">',
        ]
    return "\n".join(tags)


def _fill_block(text: str, start: str, end: str, values: Mapping[str, str] | None) -> str:
    """values 為 None 時移除整段；否則把段落裡的 token 換成跳脫後的值。"""
    i, j = text.find(start), text.find(end)
    if i < 0 or j < i:
        return text
    if values is None:
        return text[:i] + text[j + len(end) :]
    block = text[i + len(start) : j]
    for token, value in values.items():
        block = block.replace(token, html.escape(value))
    return text[:i] + block + text[j + len(end) :]


def fill_index(text: str, cfg: Config, repo: str | None) -> str:
    """repo 為 None 時移除頁尾的 GitHub 連結。

    starstrata、starfault 網址是空字串時移除頁尾對應的家族連結。
    """
    text = re.sub(r"<html lang=\"[^\"]*\"", f'<html lang="{HTML_LANG[cfg.locale]}"', text, count=1)
    text = text.replace(META_MARK, _meta_tags(cfg), 1)
    repo_values = (
        None
        if repo is None
        else {REPO_URL_TOKEN: f"https://github.com/{repo}", REPO_NAME_TOKEN: repo}
    )
    text = _fill_block(text, REPO_START, REPO_END, repo_values)
    starstrata = {STARSTRATA_URL_TOKEN: cfg.starstrata_url} if cfg.starstrata_url else None
    text = _fill_block(text, STARSTRATA_START, STARSTRATA_END, starstrata)
    starfault = {STARFAULT_URL_TOKEN: cfg.starfault_url} if cfg.starfault_url else None
    return _fill_block(text, STARFAULT_START, STARFAULT_END, starfault)


def version_assets(text: str, root: Path) -> str:
    """在 css、js 的網址加上 ?v=內容 hash，檔案一改網址就變，瀏覽器不會沿用快取。

    root 底下找不到的檔案維持原樣。
    """

    def repl(m: re.Match[str]) -> str:
        if ".." in m["name"].split("/"):
            return m[0]
        path = root / m["name"]
        if not path.is_file():
            return m[0]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()[:10]
        return f'{m["attr"]}="{m["name"]}?v={digest}"'

    return _ASSET.sub(repl, text)
