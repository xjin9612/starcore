"""文章驗證（articles）、內文轉換（render）與網站資料（build）的測試。"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from starcore.articles import ArticleError, load_articles, parse_front_matter
from starcore.build import SiteData, write_data
from starcore.render import TEXT_MAX, plain_text, render_body
from starcore.vocab import Vocab, VocabError, load_vocab, parse_vocab
from tests.scripts import load_script

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
NOW = datetime(2026, 11, 25, 0, 30, tzinfo=UTC)

GOOD = """---
title: Demo
summary: 一句話
discovered: 2026-11-25
repo: o/demo
tags: [python, cli-tools, stable]
rating: 推薦
source: 社群
source_url: https://example.com/post/#/a   # 註解；網址裡的 # 不是註解
---
# Demo

## 📌 項目簡介

<script>alert(1)</script> 與 [外部連結](https://example.com) 和 `code`。

| a | b |
|---|:-:|
| 1 | 2 |

## 📌 項目簡介
"""


@pytest.fixture(scope="module")
def vocab() -> Vocab:
    return load_vocab(ROOT / "tags.toml")


def write_articles(root: Path, files: dict[str, str]) -> Path:
    art = root / "articles"
    art.mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        p = art / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return art


def build(
    tmp_path: Path, vocab: Vocab, files: dict[str, str], meta: dict[str, Any] | None = None
) -> list[str]:
    """建置到 tmp_path/out，回傳錯誤訊息；有錯誤時不寫任何檔案。"""
    articles, errors = load_articles(write_articles(tmp_path, files), vocab)
    if not errors:
        data = SiteData(articles, vocab, meta or {}, "zh-TW", "Asia/Taipei", NOW)
        write_data(tmp_path / "out", data)
    return errors


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def test_good_article(tmp_path: Path, vocab: Vocab) -> None:
    errors = build(tmp_path, vocab, {"o/demo.md": GOOD}, {"o/demo": {"stars": 5, "archived": True}})
    assert errors == []
    a = read(tmp_path / "out/articles.json")["items"][0]
    assert a["rating"] == "rec" and a["source"] == "community"
    assert a["source_url"] == "https://example.com/post/#/a"
    assert a["repo_meta"] == {"stars": 5, "archived": True}
    doc = read(tmp_path / "out/articles/o/demo.json")
    html = doc["html"]
    assert "<h1" not in html and "<h2" not in html  # # 標題不輸出，## 下移成 h3
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert 'target="_blank" rel="noopener noreferrer"' in html
    assert "<code>code</code>" in html and 'class="md-table"' in html
    assert [x["id"] for x in doc["toc"]] == ["項目簡介", "項目簡介-2"]
    meta = read(tmp_path / "out/meta.json")
    assert meta["count"] == 1 and meta["archived"] == 1 and meta["ratings"]["rec"] == 1


def test_missing_repo_meta_is_marked(tmp_path: Path, vocab: Vocab) -> None:
    assert build(tmp_path, vocab, {"o/demo.md": GOOD}) == []
    item = read(tmp_path / "out/articles.json")["items"][0]
    assert item["repo_meta"] == {"missing": True}


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (
            ("[python, cli-tools, stable]", "[python, cli-tools, nope]"),
            "tags.toml 沒有這些標籤：nope",
        ),
        (("[python, cli-tools, stable]", "[cli-tools, stable, ai]"), "缺少「程式語言 & 框架」標籤"),
        (("[python, cli-tools, stable]", "[python, stable]"), "標籤要 3 到 5 個"),
        (("[python, cli-tools, stable]", "[python, cli-tools, python]"), "標籤重複"),
        (("rating: 推薦", "rating: 5 星"), "rating 只能是"),
        (("source: 社群", "source: 朋友"), "source 只能是"),
        (("repo: o/demo", "repo: o/other"), "檔案路徑是 o/demo"),
        (("repo: o/demo", "repo: O/Demo"), "檔案路徑是 o/demo"),
        (("discovered: 2026-11-25", "discovered: 2026/11/25"), "discovered 不是 YYYY-MM-DD"),
        (("discovered: 2026-11-25", "discovered: 20261125"), "discovered 不是 YYYY-MM-DD"),
        (("discovered: 2026-11-25", "discovered: 2026-02-30"), "discovered 不是 YYYY-MM-DD"),
        (("summary: 一句話", "summary: " + "字" * 61), "summary 超過 60 字"),
        (
            ("source_url: https://example.com/post/#/a", "source_url: http://e.com"),
            "source_url 必須是",
        ),
        (("title: Demo", "title: Demo\nhomepage:"), "homepage 必須是"),
        (("title: Demo", "title: Demo\nauthor: me"), "不認得的欄位 author"),
        (("title: Demo\n", ""), "缺少欄位 title"),
        (("title: Demo", "title: [Demo]"), "title 不能是清單"),
        (("title: Demo", "title: Demo\ntitle: Again"), "欄位 title 重複"),
        (("title: Demo", "Title: Demo"), "第 2 行格式不對"),
        (
            ("tags: [python, cli-tools, stable]", "tags: [python, cli-tools"),
            "tags 的清單沒有結尾的 ]",
        ),
    ],
)
def test_invalid_article_fails_build(
    tmp_path: Path, vocab: Vocab, change: tuple[str, str], message: str
) -> None:
    errors = build(tmp_path, vocab, {"o/demo.md": GOOD.replace(*change)})
    assert len(errors) == 1 and message in errors[0], errors
    assert not (tmp_path / "out").exists()


def test_summary_of_exactly_60_characters_is_allowed(tmp_path: Path, vocab: Vocab) -> None:
    assert build(tmp_path, vocab, {"o/demo.md": GOOD.replace("一句話", "字" * 60)}) == []


def test_tag_count_boundaries(tmp_path: Path, vocab: Vocab) -> None:
    five = "[python, cli-tools, stable, ai, automation]"
    six = "[python, cli-tools, stable, ai, automation, learning]"
    tags = "[python, cli-tools, stable]"
    assert build(tmp_path / "a", vocab, {"o/demo.md": GOOD.replace(tags, five)}) == []
    errors = build(tmp_path / "b", vocab, {"o/demo.md": GOOD.replace(tags, six)})
    assert any("目前 6 個" in e for e in errors)


def test_every_error_of_every_article_is_listed(tmp_path: Path, vocab: Vocab) -> None:
    bad = GOOD.replace("rating: 推薦", "rating: 好").replace("source: 社群", "source: 朋友")
    errors = build(tmp_path, vocab, {"o/demo.md": bad, "p/demo.md": GOOD})
    assert len(errors) == 2
    assert "rating 只能是" in errors[0] and "source 只能是" in errors[0]
    assert "p/demo.md" in errors[1] and "檔案路徑是 p/demo" in errors[1]


def test_duplicate_repo_ignoring_case_fails(tmp_path: Path, vocab: Vocab) -> None:
    files = {"o/demo.md": GOOD, "O/Demo.md": GOOD.replace("repo: o/demo", "repo: O/Demo")}
    if _case_insensitive(tmp_path):
        pytest.skip("檔案系統不分大小寫，無法建立只差在大小寫的兩個檔案")
    errors = build(tmp_path, vocab, files)
    assert any("同一個 repo" in e for e in errors)


def _case_insensitive(path: Path) -> bool:
    (path / "probe").write_text("", encoding="utf-8")
    return (path / "PROBE").exists()


@pytest.mark.parametrize(
    ("rel", "message"),
    [("demo.md", "文章必須放在"), ("o/x/demo.md", "文章必須放在"), ("o/de mo.md", "路徑只能用")],
)
def test_article_path_rules(tmp_path: Path, vocab: Vocab, rel: str, message: str) -> None:
    errors = build(tmp_path, vocab, {rel: GOOD})
    assert len(errors) == 1 and message in errors[0]


def test_front_matter_parser() -> None:
    fields, body = parse_front_matter("---\na: 1  # x\nb: [x, y]\n---\nbody")
    assert fields == {"a": "1", "b": ["x", "y"]} and body == "body"
    assert parse_front_matter("---\na: 1\n---")[1] == ""
    with pytest.raises(ArticleError, match="開頭沒有"):
        parse_front_matter("# no front matter")
    with pytest.raises(ArticleError, match="沒有結尾"):
        parse_front_matter("---\na: 1\n")


def test_headings_and_links() -> None:
    md = (
        "# T\n\n## A\n\n### B\n\n# Later\n\n[in](#x) [ftp](ftp://e.com) [js](javascript:alert(1))\n"
    )
    html, toc = render_body(md)
    assert '<h3 id="a">A</h3>' in html and "<h4>B</h4>" in html and "<h2>Later</h2>" in html
    assert '<a href="#x">in</a>' in html and "target" not in html
    assert "javascript:" not in html.replace("[js](javascript:alert(1))", "")
    assert toc[0].id == "a"


def test_toc_text_drops_inline_markup_and_ids_fall_back() -> None:
    _, toc = render_body("## **粗體** 與 `code`\n\n## 🔗\n\n## 🔗\n")
    assert [(t.id, t.text) for t in toc] == [
        ("粗體-與-code", "粗體 與 code"),
        ("section", "🔗"),
        ("section-2", "🔗"),
    ]


def test_tables_are_wrapped() -> None:
    html, _ = render_body("| a |\n|---|\n| 1 |\n\n`<table>`\n")
    assert html.count('<div class="md-table-wrap"><table class="md-table">') == 1
    assert html.count("</table></div>") == 1 and "&lt;table&gt;" in html


def test_plain_text_unescapes_and_truncates() -> None:
    assert plain_text("<p>a &amp; &lt;b&gt;</p>\n<p>c</p>") == "a & <b> c"
    assert len(plain_text("<p>" + "x" * (TEXT_MAX + 10) + "</p>")) == TEXT_MAX


def test_site_data_files(tmp_path: Path, vocab: Vocab) -> None:
    older = GOOD.replace("o/demo", "o/older").replace("2026-11-25", "2026-11-01")
    older = older.replace("rating: 推薦", "rating: 必備")
    meta = {
        "o/demo": {"stars": 1, "archived": False, "fetched_at": "2026-11-25T00:10:00+00:00"},
        "o/older": {"stars": 2, "archived": True, "fetched_at": "2026-11-24T00:10:00+00:00"},
        "x/unused": {"stars": 3, "fetched_at": "2026-11-26T00:10:00+00:00"},
    }
    articles, errors = load_articles(
        write_articles(tmp_path, {"o/demo.md": GOOD, "o/older.md": older}), vocab
    )
    assert errors == []
    data = SiteData(
        articles,
        vocab,
        meta,
        "en",
        "UTC",
        NOW,
        tracked={"o/older"},
        trending={"o/demo"},
        starstrata_url="https://s.example/",
    )
    write_data(tmp_path / "out", data)
    items = read(tmp_path / "out/articles.json")["items"]
    assert [i["repo"] for i in items] == ["o/demo", "o/older"]
    assert [(i["in_starstrata"], i["trending"]) for i in items] == [(False, True), (True, False)]
    assert items[0]["text"].startswith("📌 項目簡介 <script>alert(1)</script> 與 外部連結")
    assert read(tmp_path / "out/meta.json") == {
        "count": 2,
        "ratings": {"must": 1, "rec": 1, "ref": 0, "watch": 0},
        "archived": 1,
        "latest": "2026-11-25",
        "repo_meta_at": "2026-11-25T00:10:00+00:00",
        "generated_at": "2026-11-25T00:30:00+00:00",
        "locale": "en",
        "timezone": "UTC",
        "starstrata_url": "https://s.example/",
    }
    tags = read(tmp_path / "out/tags.json")
    assert [r["key"] for r in tags["ratings"]] == ["must", "rec", "ref", "watch"]
    assert set(tags["ratings"][0]) == {"key", "label", "label_en", "desc", "desc_en"}
    assert set(tags["sources"][0]) == {"key", "label", "label_en"}
    lang = tags["categories"][0]
    assert lang["key"] == "lang" and lang["required"] is True
    assert {t["tag"]: t["count"] for t in lang["tags"]}["python"] == 2
    assert set(lang["tags"][0]) == {"tag", "desc", "desc_en", "count"}


def test_empty_site(tmp_path: Path, vocab: Vocab) -> None:
    write_data(tmp_path, SiteData([], vocab, {}, "zh-TW", "Asia/Taipei", NOW))
    meta = read(tmp_path / "meta.json")
    assert meta["count"] == 0 and meta["latest"] is None and meta["repo_meta_at"] is None
    assert read(tmp_path / "articles.json") == {"items": []}


def test_vocab_rules() -> None:
    def base() -> dict[str, Any]:
        rating = {"key": "a", "label": "A", "label_en": "A", "desc": "d", "desc_en": "d"}
        tag = {"tag": "x", "desc": "d", "desc_en": "d"}
        category = {"key": "c", "label": "C", "label_en": "C", "required": True, "tags": [tag]}
        return {
            "ratings": [rating],
            "sources": [{"key": "s", "label": "S", "label_en": "S"}],
            "category": [category],
        }

    assert parse_vocab(base()).required_labels == ["C"]
    broken = base()
    broken["category"].append(dict(broken["category"][0], key="d", required=False))
    with pytest.raises(VocabError, match="標籤重複：x"):
        parse_vocab(broken)
    broken = base()
    broken["category"][0]["required"] = False
    with pytest.raises(VocabError, match="required"):
        parse_vocab(broken)
    broken = base()
    del broken["ratings"][0]["desc_en"]
    with pytest.raises(VocabError, match="desc_en"):
        parse_vocab(broken)


def test_sample_articles_build(tmp_path: Path, vocab: Vocab) -> None:
    articles, errors = load_articles(FIXTURES / "articles", vocab)
    assert errors == [] and len(articles) == 10
    write_data(
        tmp_path,
        SiteData(articles, vocab, read(FIXTURES / "repo_meta.json"), "zh-TW", "Asia/Taipei", NOW),
    )
    assert read(tmp_path / "meta.json")["count"] == 10


def test_sample_articles_match_generator(tmp_path: Path) -> None:
    samples = load_script(FIXTURES / "make_samples.py")
    assert samples.write_samples(tmp_path) == 10
    generated = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob("*.md")}
    fixtures = FIXTURES / "articles"
    assert generated == {p.relative_to(fixtures): p.read_bytes() for p in fixtures.rglob("*.md")}
