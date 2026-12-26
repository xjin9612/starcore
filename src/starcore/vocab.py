"""讀取並驗證 tags.toml：推薦程度、來源與標籤分類的唯一來源。"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class VocabError(ValueError):
    pass


# 代碼與標籤會出現在網址參數與文章的逗號清單裡。
_KEY = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

_RATING_KEYS = ("key", "label", "label_en", "desc", "desc_en")
_SOURCE_KEYS = ("key", "label", "label_en")
_CATEGORY_KEYS = ("key", "label", "label_en", "required", "tags")
_TAG_KEYS = ("tag", "desc", "desc_en")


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


def _code(entry: dict[str, Any], key: str, where: str) -> str:
    value = _str(entry, key, where)
    if not _KEY.fullmatch(value):
        raise VocabError(f"{where} 的 {key} 只能用小寫英數與 -：{value!r}")
    return value


def _known(entry: dict[str, Any], allowed: tuple[str, ...], where: str) -> None:
    unknown = sorted(set(entry) - set(allowed))
    if unknown:
        raise VocabError(f"{where} 有未知的鍵：{', '.join(unknown)}")


def _entries(raw: Any, where: str, allowed: tuple[str, ...]) -> list[dict[str, Any]]:
    if not isinstance(raw, list) or not raw or not all(isinstance(x, dict) for x in raw):
        raise VocabError(f"{where} 必須是非空的表格陣列")
    for entry in raw:
        _known(entry, allowed, where)
    return raw


def _unique(values: list[str], what: str) -> None:
    dup = sorted({v for v in values if values.count(v) > 1})
    if dup:
        raise VocabError(f"{what}重複：{', '.join(dup)}")


def parse_vocab(data: dict[str, Any]) -> Vocab:
    _known(data, ("ratings", "sources", "category"), "tags.toml")
    ratings = tuple(
        Rating(_code(r, "key", "ratings"), *(_str(r, k, "ratings") for k in _RATING_KEYS[1:]))
        for r in _entries(data.get("ratings"), "ratings", _RATING_KEYS)
    )
    sources = tuple(
        Source(_code(s, "key", "sources"), *(_str(s, k, "sources") for k in _SOURCE_KEYS[1:]))
        for s in _entries(data.get("sources"), "sources", _SOURCE_KEYS)
    )
    categories = []
    for c in _entries(data.get("category"), "category", _CATEGORY_KEYS):
        key = _code(c, "key", "category")
        required = c.get("required", False)
        if not isinstance(required, bool):
            raise VocabError(f"分類 {key} 的 required 必須是 true 或 false")
        where = f"分類 {key} 的 tags"
        tags = tuple(
            Tag(_code(t, "tag", where), _str(t, "desc", where), _str(t, "desc_en", where))
            for t in _entries(c.get("tags"), where, _TAG_KEYS)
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
    _unique([c.label for c in vocab.categories], "分類的 label ")
    _unique([t.tag for c in vocab.categories for t in c.tags], "標籤")
    if not vocab.required_labels:
        raise VocabError("至少要有一個 required = true 的分類")
    return vocab


def load_vocab(path: Path) -> Vocab:
    try:
        # Windows 的編輯器存成 UTF-8 時常在開頭加 BOM，tomllib 不接受。
        data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise VocabError(f"無法讀取 {path}：{e}") from None
    return parse_vocab(data)
