"""產生網站資料 data/*.json。格式見 docs/DEVELOPMENT.md「網站資料」。"""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from starcore.articles import Article
from starcore.render import plain_text, render_body
from starcore.starstrata import Boards
from starcore.vocab import Vocab

type RepoMeta = Mapping[str, Mapping[str, Any]]


@dataclass(frozen=True)
class SiteData:
    """建置網站資料需要的全部輸入。"""

    articles: list[Article]
    vocab: Vocab
    repo_meta: RepoMeta
    """repo_meta.json 的內容；沒有條目的文章視為查不到。"""
    locale: str
    timezone: str
    generated_at: datetime
    tracked: Mapping[str, str] = field(default_factory=dict)
    """starstrata 有追蹤的 repo：小寫的 owner/name → starstrata 用的名稱。"""
    trending: Boards = field(default_factory=dict)
    trending_date: str | None = None
    """trending 的資料日期；None 表示不知道。"""
    starstrata_url: str | None = None


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    path.write_text(text, encoding="utf-8")


def _item(a: Article, meta: Mapping[str, Any], data: SiteData) -> dict[str, Any]:
    return {
        "repo": a.repo,
        "title": a.title,
        "summary": a.summary,
        "discovered": a.discovered,
        "homepage": a.homepage,
        "tags": list(a.tags),
        "rating": a.rating,
        "source": a.source,
        "source_url": a.source_url,
        "repo_meta": dict(meta),
        "starstrata_repo": data.tracked.get(a.repo.lower()),
        "trending": a.repo.lower() in data.trending,
        "trending_boards": [list(b) for b in data.trending.get(a.repo.lower(), ())],
    }


def write_data(out: Path, data: SiteData) -> None:
    """out 是網站的 data/ 目錄。同名檔案會被覆寫，多出的舊檔不會刪除。"""
    articles = sorted(data.articles, key=lambda a: a.repo.lower())
    articles.sort(key=lambda a: a.discovered, reverse=True)
    items = []
    search = []
    for a in articles:
        body, toc = render_body(a.body)
        meta = data.repo_meta.get(a.repo) or {"missing": True}
        items.append(_item(a, meta, data))
        search.append({"repo": a.repo, "text": plain_text(body)})
        owner, name = a.repo.split("/")
        doc = {"repo": a.repo, "html": body, "toc": [{"id": t.id, "text": t.text} for t in toc]}
        write_json(out / "articles" / owner / f"{name}.json", doc)
    write_json(out / "articles.json", {"items": items})
    write_json(out / "search.json", {"items": search})

    counts = Counter(t for a in articles for t in a.tags)
    v = data.vocab
    write_json(
        out / "tags.json",
        {
            "ratings": [
                {"key": r.key, "label": r.label, "label_en": r.label_en}
                | {"desc": r.desc, "desc_en": r.desc_en}
                for r in v.ratings
            ],
            "sources": [
                {"key": s.key, "label": s.label, "label_en": s.label_en} for s in v.sources
            ],
            "categories": [
                {
                    "key": c.key,
                    "label": c.label,
                    "label_en": c.label_en,
                    "required": c.required,
                    "tags": [
                        {"tag": t.tag, "desc": t.desc, "desc_en": t.desc_en}
                        | {"count": counts.get(t.tag, 0)}
                        for t in c.tags
                    ],
                }
                for c in v.categories
            ],
        },
    )

    fetched = [
        datetime.fromisoformat(i["repo_meta"]["fetched_at"])
        for i in items
        if i["repo_meta"].get("fetched_at")
    ]
    write_json(
        out / "meta.json",
        {
            "count": len(items),
            "ratings": {r.key: sum(1 for a in articles if a.rating == r.key) for r in v.ratings},
            "archived": sum(1 for i in items if i["repo_meta"].get("archived") is True),
            "latest": articles[0].discovered if articles else None,
            "repo_meta_at": max(fetched).isoformat() if fetched else None,
            "generated_at": data.generated_at.isoformat(timespec="seconds"),
            "locale": data.locale,
            "timezone": data.timezone,
            "starstrata_url": data.starstrata_url,
            "trending_date": data.trending_date,
        },
    )
