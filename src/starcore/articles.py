"""讀取並驗證 articles/<owner>/<name>.md。欄位規則與 skills/starcore-article/SKILL.md 一致。"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from starcore.render import images, malformed_links, valid_link
from starcore.vocab import Rating, Source, Vocab

REQUIRED = ("title", "summary", "discovered", "repo", "tags", "rating", "source")
OPTIONAL = ("homepage", "source_url")
TAGS_MIN, TAGS_MAX = 3, 5
SUMMARY_MAX = 60
TITLE_MAX = 100
# 這些欄位的值顯示在網站上；值裡的「空白 + #」會被當成註解截掉，所以不接受。
NO_COMMENT = ("title", "summary")

# GitHub 的 owner 與 repo 名稱只含這些字元。
_SEGMENT = re.compile(r"[A-Za-z0-9_.-]+")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# 只把「空白 + #」當註解，網址裡的 /#/ 不受影響。
_COMMENT = re.compile(r"\s+#.*$")
_FIELD = re.compile(r"([a-z_]+):\s*(.*)")

type FieldValue = str | list[str]


@dataclass(frozen=True)
class FrontMatter:
    fields: dict[str, FieldValue]
    body: str
    errors: list[str]
    broken: frozenset[str]
    """清單沒有結尾的欄位：不在 fields 裡，也不算缺少。"""


class ArticleError(ValueError):
    pass


@dataclass(frozen=True)
class Article:
    repo: str
    title: str
    summary: str
    discovered: str
    tags: tuple[str, ...]
    rating: str
    """推薦程度的代碼（tags.toml 的 key），不是文章裡寫的 label。"""
    source: str
    """來源的代碼（tags.toml 的 key）。"""
    homepage: str | None
    source_url: str | None
    body: str
    """欄位區之後的 Markdown。"""


def valid_segment(name: str) -> bool:
    return bool(_SEGMENT.fullmatch(name)) and name not in (".", "..")


def parse_front_matter(text: str) -> FrontMatter:
    """只支援 skill 規定的寫法：`key: value`、`key: [a, b]`、行尾 ` # 註解`。

    找不到欄位區塊時丟出 ArticleError；區塊裡格式不對的行列在 errors，其他行照常解析。
    """
    if not text.startswith("---\n"):
        raise ArticleError("檔案開頭沒有 --- 欄位區塊")
    lines = text[4:].split("\n")
    try:
        end = lines.index("---")
    except ValueError:
        raise ArticleError("欄位區塊沒有結尾的 ---") from None
    fields: dict[str, FieldValue] = {}
    errors: list[str] = []
    broken: set[str] = set()
    for no, raw in enumerate(lines[:end], start=2):
        line = _COMMENT.sub("", raw).strip()
        if not line:
            continue
        m = _FIELD.fullmatch(line)
        if not m:
            errors.append(f"第 {no} 行格式不對：{raw!r}")
            continue
        key, value = m.groups()
        if key in NO_COMMENT and line != raw.strip():
            errors.append(f"{key} 不能含「空白 + #」，# 之後會被當成註解")
        if key in fields or key in broken:
            errors.append(f"欄位 {key} 重複")
            continue
        if value.startswith("["):
            if not value.endswith("]"):
                errors.append(f"{key} 的清單沒有結尾的 ]")
                broken.add(key)
                continue
            fields[key] = [v.strip() for v in value[1:-1].split(",") if v.strip()]
        else:
            fields[key] = value
    return FrontMatter(fields, "\n".join(lines[end + 1 :]), errors, frozenset(broken))


def _quoted(value: str) -> bool:
    return len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'"


def validate(front: FrontMatter, path_repo: str, vocab: Vocab) -> Article:
    """path_repo 是由檔案路徑得到的 owner/name。所有錯誤合併成一個 ArticleError。

    欄位缺少、寫成清單或加了引號時，只略過依賴該欄位的檢查，其他檢查照常進行。
    """
    fields, body = front.fields, front.body
    errors = list(front.errors)
    errors += [f"不認得的欄位 {k}" for k in fields if k not in REQUIRED + OPTIONAL]
    errors += [f"缺少欄位 {k}" for k in REQUIRED if not fields.get(k) and k not in front.broken]
    scalar: dict[str, str] = {}
    for key, value in fields.items():
        if key == "tags" or key not in REQUIRED + OPTIONAL:
            continue
        if isinstance(value, list):
            errors.append(f"{key} 不能是清單")
        elif _quoted(value):
            errors.append(f"{key} 的值不要加引號")
        elif value or key in OPTIONAL:
            scalar[key] = value

    if "repo" in scalar and scalar["repo"] != path_repo:
        errors.append(f"repo 是 {scalar['repo']}，但檔案路徑是 {path_repo}")
    discovered = scalar.get("discovered")
    if discovered is not None:
        try:
            if not _DATE.fullmatch(discovered):
                raise ValueError
            date.fromisoformat(discovered)
        except ValueError:
            errors.append(f"discovered 不是 YYYY-MM-DD：{discovered}")
    if len(scalar.get("title", "")) > TITLE_MAX:
        errors.append(f"title 超過 {TITLE_MAX} 字元")
    if len(scalar.get("summary", "")) > SUMMARY_MAX:
        errors.append(f"summary 超過 {SUMMARY_MAX} 字元")
    errors += [f"內文不支援圖片：{src}" for src in images(body)]
    errors += [f"內文的連結網址格式不對：{href}" for href in malformed_links(body)]

    raw_tags = fields.get("tags") or []
    tags = raw_tags if isinstance(raw_tags, list) else [raw_tags]
    if any(_quoted(t) for t in tags):
        errors.append("tags 的值不要加引號")
    elif tags:
        errors += _tag_errors(tags, vocab)

    rating: Rating | None = None
    source: Source | None = None
    if "rating" in scalar:
        rating = vocab.rating_by_label(scalar["rating"])
        if rating is None:
            errors.append(f"rating 只能是 {'、'.join(r.label for r in vocab.ratings)}")
    if "source" in scalar:
        source = vocab.source_by_label(scalar["source"])
        if source is None:
            errors.append(f"source 只能是 {'、'.join(s.label for s in vocab.sources)}")
    for key in OPTIONAL:
        if key in scalar and not (scalar[key].startswith("https://") and valid_link(scalar[key])):
            errors.append(f"{key} 必須是以 https:// 開頭的完整網址")
    if errors or rating is None or source is None or discovered is None:
        raise ArticleError("；".join(errors))
    return Article(
        repo=scalar["repo"],
        title=scalar["title"],
        summary=scalar["summary"],
        discovered=discovered,
        tags=tuple(tags),
        rating=rating.key,
        source=source.key,
        homepage=scalar.get("homepage"),
        source_url=scalar.get("source_url"),
        body=body,
    )


def _tag_errors(tags: list[str], vocab: Vocab) -> list[str]:
    errors: list[str] = []
    unknown = [t for t in tags if vocab.category_of(t) is None]
    if unknown:
        errors.append(
            f"tags.toml 沒有這些標籤：{', '.join(unknown)}（要用新標籤，先加進 tags.toml）"
        )
    if not TAGS_MIN <= len(tags) <= TAGS_MAX:
        errors.append(f"標籤要 {TAGS_MIN} 到 {TAGS_MAX} 個，目前 {len(tags)} 個")
    if len(set(tags)) != len(tags):
        errors.append("標籤重複")
    if not any((c := vocab.category_of(t)) is not None and c.required for t in tags):
        errors.append("缺少「" + "」或「".join(vocab.required_labels) + "」標籤")
    return errors


def load_articles(root: Path, vocab: Vocab) -> tuple[list[Article], list[str]]:
    """讀取 root/<owner>/<name>.md，回傳 (通過驗證的文章, 錯誤訊息)。有錯誤時不應輸出網站。

    root 底下除了 .gitkeep，每個檔案都必須是合法路徑的文章。
    """
    if not root.is_dir():
        return [], [f"{root} 不是目錄"]
    articles: list[Article] = []
    errors: list[str] = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.name != ".gitkeep"):
        rel = path.relative_to(root)
        if path.suffix != ".md" or len(rel.parts) != 2:
            errors.append(f"{path}：文章必須是 {root}/<owner>/<name>.md")
            continue
        owner, name = rel.parts[0], path.stem
        if not (valid_segment(owner) and valid_segment(name)):
            errors.append(f"{path}：路徑只能用英數、_、.、-")
            continue
        try:
            text = path.read_text(encoding="utf-8-sig")
            articles.append(validate(parse_front_matter(text), f"{owner}/{name}", vocab))
        except ArticleError as e:
            errors.append(f"{path}：{e}")
        except (OSError, UnicodeDecodeError) as e:
            errors.append(f"{path}：無法讀取（{e}）")
    counts = Counter(a.repo.lower() for a in articles)
    dup = sorted(r for r, n in counts.items() if n > 1)
    if dup:
        errors.append("同一個 repo（不分大小寫）有多篇文章：" + "、".join(dup))
    return articles, errors
