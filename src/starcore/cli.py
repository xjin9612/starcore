"""命令列入口。指令說明見 docs/DEVELOPMENT.md「命令列」。"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from starcore.articles import load_articles
from starcore.build import SiteData
from starcore.config import Config, ConfigError, load_config
from starcore.site import SiteError, build_site
from starcore.site_page import SOCIAL_PREVIEW, detect_repo
from starcore.vocab import VocabError, load_vocab

log = logging.getLogger("starcore")

# 設定、詞彙清單或文章有錯誤，沒有產生任何輸出。
EXIT_USAGE = 2


class UsageError(Exception):
    pass


def load_repo_meta(path: Path) -> dict[str, dict[str, Any]]:
    """檔案不存在時回傳空的 dict，所有文章都視為查不到。"""
    if not path.exists():
        log.warning("找不到 %s，所有文章的 repo 資訊都會顯示查不到", path)
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise UsageError(f"無法讀取 {path}：{e}") from None
    if not isinstance(data, dict) or not all(isinstance(v, dict) for v in data.values()):
        raise UsageError(f"{path} 必須是 {{owner/name: {{...}}}} 的物件")
    return data


def cmd_site(args: argparse.Namespace, cfg: Config) -> int:
    vocab = load_vocab(args.tags)
    articles, errors = load_articles(args.articles, vocab)
    if errors:
        for error in errors:
            log.error("%s", error)
        log.error("%d 個錯誤，沒有產生網站", len(errors))
        return EXIT_USAGE
    data = SiteData(
        articles=articles,
        vocab=vocab,
        repo_meta=load_repo_meta(args.repo_meta),
        locale=cfg.locale,
        timezone=cfg.timezone,
        generated_at=datetime.now(UTC),
        starstrata_url=cfg.starstrata_url or None,
    )
    assets = [args.assets / "icon.svg", args.assets / SOCIAL_PREVIEW]
    build_site(args.out, args.web, assets, cfg, data, detect_repo(os.environ, Path.cwd()))
    log.info("網站已產生到 %s：%d 篇文章", args.out, len(articles))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="starcore", description="GitHub 項目評測文章站")
    parser.add_argument("--config", type=Path, default=Path("config.toml"))
    parser.add_argument("--articles", type=Path, default=Path("articles"), help="文章目錄")
    parser.add_argument("--repo-meta", type=Path, default=Path("repo_meta.json"))
    sub = parser.add_subparsers(dest="command", required=True)
    p_site = sub.add_parser("site", help="驗證文章並產生靜態網站")
    p_site.add_argument("--out", type=Path, default=Path("_site"), help="輸出目錄，會先清空")
    p_site.add_argument("--tags", type=Path, default=Path("tags.toml"), help="詞彙清單")
    p_site.add_argument("--web", type=Path, default=Path("web"), help="前端靜態檔目錄")
    p_site.add_argument("--assets", type=Path, default=Path("assets"), help="icon 與分享圖目錄")
    return parser


_COMMANDS = {"site": cmd_site}


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", stream=sys.stderr)
    args = build_parser().parse_args(argv)
    try:
        cfg = load_config(args.config)
        return _COMMANDS[args.command](args, cfg)
    except (ConfigError, VocabError, SiteError, UsageError) as e:
        log.error("%s", e)
        return EXIT_USAGE
