from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from starcore.vocab import VocabError, load_vocab, parse_vocab

ROOT = Path(__file__).resolve().parent.parent

type Data = dict[str, Any]


def base() -> Data:
    rating = {"key": "a", "label": "A", "label_en": "A", "desc": "d", "desc_en": "d"}
    tag = {"tag": "x", "desc": "d", "desc_en": "d"}
    category = {"key": "c", "label": "C", "label_en": "C", "required": True, "tags": [tag]}
    return {
        "ratings": [rating],
        "sources": [{"key": "s", "label": "S", "label_en": "S"}],
        "category": [category],
    }


def test_repo_tags_toml_is_valid() -> None:
    vocab = load_vocab(ROOT / "tags.toml")
    assert vocab.required_labels


def test_minimal_vocab() -> None:
    vocab = parse_vocab(base())
    assert vocab.required_labels == ["C"]
    assert vocab.category_of("x") is not None and vocab.category_of("y") is None


def _second(field: str, **changes: Any) -> Callable[[Data], None]:
    def edit(d: Data) -> None:
        d[field].append(dict(d[field][0], **changes))

    return edit


def _set(path: tuple[Any, ...], value: Any) -> Callable[[Data], None]:
    def edit(d: Data) -> None:
        target = d
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value

    return edit


def _delete(path: tuple[Any, ...]) -> Callable[[Data], None]:
    def edit(d: Data) -> None:
        target = d
        for key in path[:-1]:
            target = target[key]
        del target[path[-1]]

    return edit


TAG = ("category", 0, "tags", 0)


@pytest.mark.parametrize(
    ("edit", "message"),
    [
        (_second("ratings", label="B"), "推薦程度的 key 重複：a"),
        (_second("ratings", key="b"), "推薦程度的 label 重複：A"),
        (_second("sources", label="T"), "來源的 key 重複：s"),
        (_second("sources", key="t"), "來源的 label 重複：S"),
        (
            _second("category", label="D", tags=[{"tag": "y", "desc": "d", "desc_en": "d"}]),
            "分類的 key 重複：c",
        ),
        (
            _second("category", key="d", tags=[{"tag": "y", "desc": "d", "desc_en": "d"}]),
            "分類的 label 重複：C",
        ),
        (_second("category", key="d", label="D"), "標籤重複：x"),
        (_set(("category", 0, "required"), False), "至少要有一個 required = true 的分類"),
        (_set(("category", 0, "required"), "yes"), "分類 c 的 required 必須是 true 或 false"),
        (_delete(("ratings", 0, "desc_en")), "ratings 的 desc_en 必須是非空字串"),
        (_set(("ratings",), []), "ratings 必須是非空的表格陣列"),
        (_set(("sources", 0, "extra"), 1), "sources 有未知的鍵：extra"),
        (_set(("category", 0, "requried"), True), "category 有未知的鍵：requried"),
        (_set((*TAG, "note"), "n"), "分類 c 的 tags 有未知的鍵：note"),
        (_set(("rating",), []), "tags.toml 有未知的鍵：rating"),
        (_set((*TAG, "tag"), "Has Space"), "分類 c 的 tags 的 tag 只能用小寫英數與 -"),
        (_set((*TAG, "tag"), "a,b"), "只能用小寫英數與 -"),
        (_set(("ratings", 0, "key"), "Must"), "ratings 的 key 只能用小寫英數與 -"),
    ],
)
def test_invalid_vocab(edit: Callable[[Data], None], message: str) -> None:
    data = base()
    edit(data)
    with pytest.raises(VocabError) as e:
        parse_vocab(data)
    assert message in str(e.value)


def test_vocab_with_a_bom_is_accepted(tmp_path: Path) -> None:
    source = ROOT / "tests" / "fixtures" / "tags.toml"
    path = tmp_path / "tags.toml"
    path.write_bytes(b"\xef\xbb\xbf" + source.read_bytes())
    assert load_vocab(path) == load_vocab(source)


@pytest.mark.parametrize(
    "content", [b"ratings = [", "# \u8a3b\n".encode("big5"), None], ids=["toml", "big5", "missing"]
)
def test_unreadable_vocab(tmp_path: Path, content: bytes | None) -> None:
    path = tmp_path / "tags.toml"
    if content is not None:
        path.write_bytes(content)
    with pytest.raises(VocabError, match="無法讀取"):
        load_vocab(path)
