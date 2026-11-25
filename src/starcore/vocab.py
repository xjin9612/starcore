"""讀取並驗證 tags.toml：推薦程度、來源與標籤分類的唯一來源。"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class VocabError(ValueError):
    pass


@dataclass(frozen=True)
class Rating:
    key: str
    label: str
    label_en: str
    desc: str
    desc_en: str


@dataclass(frozen=True)
class Source:
    key: str
    label: str
    label_en: str


@dataclass(frozen=True)
class Tag:
    tag: str
    desc: str
    desc_en: str


@dataclass(frozen=True)
class Category:
    key: str
    label: str
    label_en: str
    required: bool
    tags: tuple[Tag, ...]


@dataclass(frozen=True)
class Vocab:
    ratings: tuple[Rating, ...]
    sources: tuple[Source, ...]
    categories: tuple[Category, ...]

    def rating_by_label(self, label: str) -> Rating | None:
        return next((r for r in self.ratings if r.label == label), None)

    def source_by_label(self, label: str) -> Source | None:
        return next((s for s in self.sources if s.label == label), None)

    def category_of(self, tag: str) -> Category | None:
        return next((c for c in self.categories if any(t.tag == tag for t in c.tags)), None)

    @property
    def required_labels(self) -> list[str]:
        return [c.label for c in self.categories if c.required]


def _str(entry: dict[str, Any], key: str, where: str) -> str:
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise VocabError(f"{where} 的 {key} 必須是非空字串")
    return value


def _entries(raw: Any, where: str) -> list[dict[str, Any]]:
    if not isinstance(raw, list) or not raw or not all(isinstance(x, dict) for x in raw):
        raise VocabError(f"{where} 必須是非空的表格陣列")
    return raw


def _unique(values: list[str], what: str) -> None:
    dup = sorted({v for v in values if values.count(v) > 1})
    if dup:
        raise VocabError(f"{what}重複：{', '.join(dup)}")


def parse_vocab(data: dict[str, Any]) -> Vocab:
    ratings = tuple(
        Rating(*(_str(r, k, "ratings") for k in ("key", "label", "label_en", "desc", "desc_en")))
        for r in _entries(data.get("ratings"), "ratings")
    )
    sources = tuple(
        Source(*(_str(s, k, "sources") for k in ("key", "label", "label_en")))
        for s in _entries(data.get("sources"), "sources")
    )
    categories = []
    for c in _entries(data.get("category"), "category"):
        key = _str(c, "key", "category")
        required = c.get("required", False)
        if not isinstance(required, bool):
            raise VocabError(f"分類 {key} 的 required 必須是 true 或 false")
        tags = tuple(
            Tag(*(_str(t, k, f"分類 {key} 的 tags") for k in ("tag", "desc", "desc_en")))
            for t in _entries(c.get("tags"), f"分類 {key} 的 tags")
        )
        categories.append(
            Category(
                key, _str(c, "label", "category"), _str(c, "label_en", "category"), required, tags
            )
        )
    vocab = Vocab(ratings, sources, tuple(categories))
    _unique([r.key for r in ratings], "推薦程度的 key ")
    _unique([r.label for r in ratings], "推薦程度的 label ")
    _unique([s.key for s in sources], "來源的 key ")
    _unique([s.label for s in sources], "來源的 label ")
    _unique([c.key for c in vocab.categories], "分類的 key ")
    _unique([t.tag for c in vocab.categories for t in c.tags], "標籤")
    if not vocab.required_labels:
        raise VocabError("至少要有一個 required = true 的分類")
    return vocab


def load_vocab(path: Path) -> Vocab:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise VocabError(f"無法讀取 {path}：{e}") from None
    return parse_vocab(data)
