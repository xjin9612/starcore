"""命令列入口。指令說明見 docs/DEVELOPMENT.md「命令列」。"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from starcore import notify, repo_meta, starstrata, telegram
from starcore.articles import Article, load_articles
from starcore.build import SiteData
from starcore.config import Config, ConfigError, load_config
from starcore.site import SiteError, build_site
from starcore.site_page import SOCIAL_PREVIEW, detect_repo
from starcore.vocab import Vocab, VocabError, load_vocab

log = logging.getLogger("starcore")

# 部分工作失敗；其餘結果照常寫入或發送。
EXIT_PARTIAL = 1
# 輸入有錯誤（設定、tags.toml、repo_meta.json、文章、環境變數、輸出目錄、git）或寫檔失敗，
# 沒有產生任何輸出。
EXIT_USAGE = 2


class UsageError(Exception):
    pass


def load_repo_meta(path: Path) -> dict[str, dict[str, Any]]:
    """檔案不存在時記警告並回傳空的 dict；讀不到或格式不對時丟出 UsageError。"""
    if not path.exists():
        log.warning("找不到 %s，所有文章都視為沒有 repo 資訊", path)
    try:
        return repo_meta.load(path)
    except (OSError, ValueError) as e:
        raise UsageError(f"無法讀取 {path}：{e}") from None


def _articles(args: argparse.Namespace, vocab: Vocab) -> list[Article] | None:
    """文章有錯誤時記下每個錯誤並回傳 None。"""
    articles, errors = load_articles(args.articles, vocab)
    if not errors:
        return articles
    for error in errors:
        log.error("%s", error)
    log.error("%d 個錯誤", len(errors))
    return None


def cmd_site(args: argparse.Namespace, cfg: Config) -> int:
    vocab = load_vocab(args.tags)
    articles = _articles(args, vocab)
    if articles is None:
        return EXIT_USAGE
    meta = load_repo_meta(args.repo_meta)
    strata = starstrata.load(
        cfg.starstrata_url,
        index_file=args.starstrata_index,
        trending_file=args.starstrata_trending,
    )
    data = SiteData(
        articles=articles,
        vocab=vocab,
        repo_meta=meta,
        locale=cfg.locale,
        timezone=cfg.timezone,
        generated_at=datetime.now(UTC),
        tracked=strata.tracked,
        trending=strata.trending,
        trending_date=strata.trending_date,
        starstrata_url=cfg.starstrata_url or None,
    )
    assets = [args.assets / "icon.svg", args.assets / SOCIAL_PREVIEW]
    repo = detect_repo(os.environ, Path.cwd())
    build_site(args.out, args.web, assets, cfg, data, repo, sources=[args.articles])
    log.info("網站已產生到 %s：%d 篇文章", args.out, len(articles))
    return 0


def cmd_meta(args: argparse.Namespace, cfg: Config) -> int:
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        raise UsageError("缺少環境變數 GITHUB_TOKEN")
    articles = _articles(args, load_vocab(args.tags))
    if articles is None:
        return EXIT_USAGE
    previous = load_repo_meta(args.repo_meta)
    repos = [a.repo for a in articles]
    targets = [r for r in repos if r not in previous] if args.only_new else repos
    fetched_at = datetime.now(UTC).isoformat(timespec="seconds")
    result = repo_meta.fetch(
        repo_meta.GitHubClient(token), targets, fetched_at, ZoneInfo(cfg.timezone)
    )
    for repo, actual in sorted(result.renamed.items()):
        log.warning("%s 在 GitHub 的名稱是 %s，請更新文章路徑與 repo 欄位", repo, actual)
    for repo, meta in sorted(result.entries.items()):
        if meta.get("missing"):
            log.warning("%s：GitHub 查不到這個 repo（刪除、轉私人或沒有權限）", repo)
    try:
        repo_meta.save(args.repo_meta, repo_meta.merge(previous, result, repos))
    except OSError as e:
        raise UsageError(f"無法寫入 {args.repo_meta}：{e}") from None
    log.info(
        "repo 資訊：查詢 %d 個，成功 %d 個，失敗 %d 個",
        len(targets),
        len(result.entries),
        len(result.failed),
    )
    return EXIT_PARTIAL if result.failed else 0


def cmd_notify(args: argparse.Namespace, cfg: Config) -> int:
    try:
        thread = telegram.thread_id(os.environ.get("TELEGRAM_THREAD_ID", ""))
    except ValueError as e:
        raise UsageError(str(e)) from None
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        log.warning("未設定 TELEGRAM_BOT_TOKEN 或 TELEGRAM_CHAT_ID，略過通知")
        return 0
    if thread is not None:
        log.info("發送到群組主題 %d", thread)
    try:
        repos = notify.added_articles(args.git_dir, args.before, args.after)
    except notify.NoBaseError as e:
        log.warning("無法判斷這次新增的文章，略過通知：%s", e)
        return 0
    except notify.GitError as e:
        raise UsageError(str(e)) from None
    if not repos:
        log.info("沒有新文章")
        return 0
    vocab = load_vocab(args.tags)
    articles = _articles(args, vocab)
    if articles is None:
        return EXIT_USAGE
    messages, unknown = notify.new_article_messages(
        repos, articles, vocab, cfg.locale, cfg.site_url
    )
    for repo in unknown:
        log.warning("%s 不在 %s，略過", repo, args.articles)
    sender = telegram.TelegramSender(token, chat_id, thread_id=thread)
    sent, failed = [], []
    for repo, text in messages:
        try:
            sender.send(text)
        except telegram.TelegramError as e:
            log.error("%s 的通知發送失敗：%s", repo, e)
            failed.append(repo)
        else:
            sent.append(repo)
    log.info("已發送 %d 則新文章通知：%s", len(sent), "、".join(sent) or "無")
    if failed:
        log.error("%d 則發送失敗：%s", len(failed), "、".join(failed))
        return EXIT_PARTIAL
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="starcore", description="GitHub 項目評測文章站")
    parser.add_argument("--config", type=Path, default=Path("config.toml"))
    parser.add_argument("--articles", type=Path, default=Path("articles"), help="文章目錄")
    parser.add_argument("--repo-meta", type=Path, default=Path("repo_meta.json"))
    parser.add_argument("--tags", type=Path, default=Path("tags.toml"), help="詞彙清單")
    sub = parser.add_subparsers(dest="command", required=True)
    p_site = sub.add_parser("site", help="驗證文章並產生靜態網站")
    p_site.add_argument(
        "--out", type=Path, default=Path("_site"), help="輸出目錄，整個換成新產生的網站"
    )
    p_site.add_argument("--web", type=Path, default=Path("web"), help="前端靜態檔目錄")
    p_site.add_argument("--assets", type=Path, default=Path("assets"), help="icon 與分享圖目錄")
    p_site.add_argument(
        "--starstrata-index", type=Path, help="改讀這個 search-index.json，不從 starstrata 網站讀取"
    )
    p_site.add_argument(
        "--starstrata-trending", type=Path, help="改讀這個 trending.json，不從 starstrata 網站讀取"
    )
    p_meta = sub.add_parser(
        "meta", help="抓取文章的 repo 資訊，寫入 repo_meta.json（需要 GITHUB_TOKEN）"
    )
    p_meta.add_argument("--only-new", action="store_true", help="只查 repo_meta.json 還沒有的 repo")
    p_notify = sub.add_parser(
        "notify",
        help="發送 before..after 之間新增文章的 Telegram 通知"
        "（需要 TELEGRAM_BOT_TOKEN、TELEGRAM_CHAT_ID）",
    )
    p_notify.add_argument("--before", required=True, help="push 之前的 commit")
    p_notify.add_argument("--after", required=True, help="push 之後的 commit")
    p_notify.add_argument("--git-dir", type=Path, default=Path("."), help="git repo 的目錄")
    return parser


_COMMANDS = {"site": cmd_site, "meta": cmd_meta, "notify": cmd_notify}


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", stream=sys.stderr)
    args = build_parser().parse_args(argv)
    try:
        cfg = load_config(args.config)
        return _COMMANDS[args.command](args, cfg)
    except (ConfigError, VocabError, SiteError, UsageError) as e:
        log.error("%s", e)
        return EXIT_USAGE
