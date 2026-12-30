"""文章驗證（articles）、內文轉換（render）與網站資料（build）的測試。"""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from starcore.articles import Article, ArticleError, load_articles, parse_front_matter, validate
from starcore.build import SiteData, write_data
from starcore.render import RESERVED_IDS, images, plain_text, render_body
from starcore.vocab import Vocab, load_vocab
from tests.scripts import load_script
from tests.support import TAGS

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
NOW = datetime(2026, 11, 25, 0, 30, tzinfo=UTC)

GOOD = """---
title: Demo
summary: 一句話
discovered: 2026-11-25
repo: o/demo
tags: [python, cli-tools, beta]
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
    return load_vocab(TAGS)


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
    """驗證文章；沒有錯誤時把網站資料寫到 tmp_path/out。回傳錯誤訊息。"""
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
    assert "<h1" not in html and "<h2" in html  # # 標題不輸出，## 維持為 h2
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
            ("[python, cli-tools, beta]", "[python, cli-tools, nope]"),
            "tags.toml 沒有這些標籤：nope",
        ),
        (("[python, cli-tools, beta]", "[cli-tools, beta, ai]"), "缺少「程式語言 & 框架」標籤"),
        (("[python, cli-tools, beta]", "[python, beta]"), "標籤要 3 到 5 個"),
        (("[python, cli-tools, beta]", "[python, cli-tools, python]"), "標籤重複"),
        (("rating: 推薦", "rating: 5 星"), "rating 只能是"),
        (("source: 社群", "source: 朋友"), "source 只能是"),
        (("repo: o/demo", "repo: o/other"), "檔案路徑是 o/demo"),
        (("repo: o/demo", "repo: O/Demo"), "檔案路徑是 o/demo"),
        (("discovered: 2026-11-25", "discovered: 2026/11/25"), "discovered 不是 YYYY-MM-DD"),
        (("discovered: 2026-11-25", "discovered: 20261125"), "discovered 不是 YYYY-MM-DD"),
        (("discovered: 2026-11-25", "discovered: 2026-02-30"), "discovered 不是 YYYY-MM-DD"),
        (("summary: 一句話", "summary: " + "字" * 61), "summary 超過 60 字元"),
        (("title: Demo", "title: " + "字" * 101), "title 超過 100 字元"),
        (("title: Demo", "title: C # 入門"), "title 不能含「空白 + #」"),
        (("summary: 一句話", "summary: 用 # 開頭"), "summary 不能含「空白 + #」"),
        (
            ("和 `code`。", "和 `code`。![圖](https://e.com/a.png)"),
            "內文不支援圖片：https://e.com/a.png",
        ),
        (
            ("source_url: https://example.com/post/#/a", "source_url: http://e.com"),
            "source_url 必須是",
        ),
        (("title: Demo", "title: Demo\nhomepage:"), "homepage 必須是"),
        (("title: Demo", "title: Demo\nhomepage: https://"), "homepage 必須是"),
        (("title: Demo", "title: Demo\nhomepage: https://a b"), "homepage 必須是"),
        (("example.com/post", "example.com:abc/post"), "source_url 必須是"),
        (("title: Demo", "title: Demo\nauthor: me"), "不認得的欄位 author"),
        (("title: Demo\n", ""), "缺少欄位 title"),
        (("title: Demo", "title:"), "缺少欄位 title"),
        (("title: Demo", 'title: "Demo: tool"'), "title 的值不要加引號"),
        (("title: Demo", "title: 'Demo: tool'"), "title 的值不要加引號"),
        (("rating: 推薦", 'rating: "推薦"'), "rating 的值不要加引號"),
        (("[python, cli-tools, beta]", '["python", cli-tools, beta]'), "tags 的值不要加引號"),
        (("title: Demo", "title: [Demo]"), "title 不能是清單"),
        (("title: Demo", "title: Demo\ntitle: Again"), "欄位 title 重複"),
        (("title: Demo", "Title: Demo"), "第 2 行格式不對"),
        (
            ("tags: [python, cli-tools, beta]", "tags: [python, cli-tools"),
            "tags 的清單沒有結尾的 ]",
        ),
    ],
)
def test_invalid_article_fails_build(
    tmp_path: Path, vocab: Vocab, change: tuple[str, str], message: str
) -> None:
    errors = build(tmp_path, vocab, {"o/demo.md": GOOD.replace(*change)})
    assert len(errors) == 1 and message in errors[0], errors


def test_length_limits_are_inclusive(tmp_path: Path, vocab: Vocab) -> None:
    text = GOOD.replace("一句話", "字" * 60).replace("title: Demo", "title: " + "字" * 100)
    assert build(tmp_path, vocab, {"o/demo.md": text}) == []


def test_hash_without_space_is_kept_in_title(tmp_path: Path, vocab: Vocab) -> None:
    text = GOOD.replace("title: Demo", "title: C#  # 語言")
    assert build(tmp_path, vocab, {"o/demo.md": text}) != []
    assert build(tmp_path, vocab, {"o/demo.md": GOOD.replace("title: Demo", "title: C#")}) == []
    assert read(tmp_path / "out/articles.json")["items"][0]["title"] == "C#"


def test_tag_count_boundaries(tmp_path: Path, vocab: Vocab) -> None:
    five = "[python, cli-tools, beta, ai, automation]"
    six = "[python, cli-tools, beta, ai, automation, learning]"
    tags = "[python, cli-tools, beta]"
    assert build(tmp_path / "a", vocab, {"o/demo.md": GOOD.replace(tags, five)}) == []
    errors = build(tmp_path / "b", vocab, {"o/demo.md": GOOD.replace(tags, six)})
    assert any("目前 6 個" in e for e in errors)


def test_every_error_of_every_article_is_listed(tmp_path: Path, vocab: Vocab) -> None:
    bad = GOOD.replace("rating: 推薦", "rating: 好").replace("source: 社群", "source: 朋友")
    errors = build(tmp_path, vocab, {"o/demo.md": bad, "p/demo.md": GOOD})
    assert len(errors) == 2
    assert "rating 只能是" in errors[0] and "source 只能是" in errors[0]
    assert "p/demo.md" in errors[1] and "檔案路徑是 p/demo" in errors[1]


@pytest.mark.parametrize(
    "field",
    [
        "title: Demo\nauthor: me",
        "title: [Demo]",
        "title:",
        "",
        'title: "Demo"',
        "title: C # 入門",
        "title: Demo\ntitle: Again",
        "title: [Demo",
        "Title: Demo",
    ],
    ids=[
        "unknown",
        "list",
        "empty",
        "missing",
        "quoted",
        "comment",
        "duplicate",
        "unclosed-list",
        "malformed-line",
    ],
)
def test_field_errors_do_not_hide_other_errors(tmp_path: Path, vocab: Vocab, field: str) -> None:
    bad = GOOD.replace("title: Demo", field).replace("rating: 推薦", "rating: 好")
    bad = bad.replace("discovered: 2026-11-25", "discovered: 2026/11/25")
    errors = build(tmp_path, vocab, {"o/demo.md": bad})
    assert len(errors) == 1
    assert "rating 只能是" in errors[0] and "discovered 不是 YYYY-MM-DD" in errors[0], errors


@pytest.mark.parametrize(
    "link",
    ["[本機](http://[localhost:3000]/)", "<http://[1:2:]>", "| [x](https://[::1]g[::1]) |"],
    ids=["host-in-brackets", "autolink", "in-a-table"],
)
def test_malformed_link_is_an_error_of_its_article(tmp_path: Path, vocab: Vocab, link: str) -> None:
    bad = GOOD.replace("| 1 | 2 |", f"| 1 | 2 |\n{link}" if "|" in link else f"\n{link}")
    errors = build(tmp_path, vocab, {"o/demo.md": bad, "p/demo.md": GOOD})
    assert len(errors) == 2 and "o/demo.md" in errors[0]
    assert "內文的連結網址格式不對：http" in errors[0]


def test_article_link_destinations(vocab: Vocab) -> None:
    links = "[段落](#intro) [網站](//example.org) [文件](http://example.org:8080/a%20b)"
    validate(parse_front_matter(GOOD + links), "o/demo", vocab)
    for href in ("docs/a.md", "../README.md", "https://", "https://a%20b"):
        with pytest.raises(ArticleError, match="內文的連結網址格式不對"):
            validate(parse_front_matter(GOOD + f"[文件]({href})"), "o/demo", vocab)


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
    [
        ("demo.md", "文章必須是"),
        ("o/x/demo.md", "文章必須是"),
        ("o/demo.MD", "文章必須是"),
        ("o/notes.txt", "文章必須是"),
        ("o/de mo.md", "路徑只能用"),
    ],
)
def test_article_path_rules(tmp_path: Path, vocab: Vocab, rel: str, message: str) -> None:
    errors = build(tmp_path, vocab, {rel: GOOD})
    assert len(errors) == 1 and message in errors[0] and rel in errors[0]


def test_gitkeep_is_ignored(tmp_path: Path, vocab: Vocab) -> None:
    assert build(tmp_path, vocab, {".gitkeep": "", "o/demo.md": GOOD}) == []


def test_articles_root_must_be_a_directory(tmp_path: Path, vocab: Vocab) -> None:
    assert load_articles(tmp_path / "missing", vocab) == ([], [f"{tmp_path / 'missing'} 不是目錄"])
    (tmp_path / "file").write_text("", encoding="utf-8")
    assert load_articles(tmp_path / "file", vocab)[1] == [f"{tmp_path / 'file'} 不是目錄"]


def test_utf8_bom_is_accepted(tmp_path: Path, vocab: Vocab) -> None:
    root = write_articles(tmp_path, {})
    (root / "o").mkdir()
    (root / "o/demo.md").write_bytes(b"\xef\xbb\xbf" + GOOD.encode())
    articles, errors = load_articles(root, vocab)
    assert errors == [] and articles[0].title == "Demo"


def test_unreadable_article_is_reported_with_the_others(tmp_path: Path, vocab: Vocab) -> None:
    root = write_articles(tmp_path, {"p/demo.md": GOOD})
    (root / "o").mkdir()
    (root / "o/demo.md").write_bytes(b"\xff\xfe---")
    _, errors = load_articles(root, vocab)
    assert len(errors) == 2
    assert "o/demo.md：無法讀取" in errors[0] and "檔案路徑是 p/demo" in errors[1]


def test_front_matter_parser() -> None:
    front = parse_front_matter("---\na: 1  # x\nb: [x, y]\n---\nbody")
    assert front.fields == {"a": "1", "b": ["x", "y"]} and front.body == "body"
    assert parse_front_matter("---\na: 1\n---").body == ""
    with pytest.raises(ArticleError, match="檔案開頭沒有"):
        parse_front_matter("# no front matter")
    with pytest.raises(ArticleError, match="沒有結尾"):
        parse_front_matter("---\na: 1\n")


def test_headings_and_links() -> None:
    md = (
        "# T\n\n## A\n\n### B\n\n###### F\n\n# Later\n\n"
        "[in](#x) [ftp](ftp://e.com) [js](javascript:alert(1)) [rel](docs/a.md)\n"
    )
    html, toc = render_body(md)
    assert '<h2 id="a">A</h2>' in html and "<h3>B</h3>" in html and "<h2>Later</h2>" in html
    assert "<h6>F</h6>" in html
    assert '<a href="#x">in</a>' in html and "target" not in html
    assert '<a href="docs/a.md">rel</a>' in html
    assert "javascript:" not in html.replace("[js](javascript:alert(1))", "")
    assert toc[0].id == "a"


@pytest.mark.parametrize("href", ["https://e.com", "http://e.com", "HTTPS://E.com", "//e.com/x"])
def test_external_links_open_in_new_tab(href: str) -> None:
    html, _ = render_body(f"[x]({href})")
    assert 'target="_blank" rel="noopener noreferrer"' in html


def test_section_ids_avoid_page_ids() -> None:
    _, toc = render_body("## Main\n\n## Live\n\n## live\n")
    assert [t.id for t in toc] == ["main-2", "live-2", "live-3"]


def test_reserved_ids_cover_lowercase_page_ids() -> None:
    text = "".join((ROOT / "web" / f).read_text(encoding="utf-8") for f in ("index.html", "app.js"))
    ids = set(re.findall(r"""\bid=["']([^"'$]+)["']""", text))
    assert ids, "找不到任何 id，檢查正規表示式"
    assert {i for i in ids if i == i.lower()} <= RESERVED_IDS


def test_images_lists_every_image() -> None:
    md = "![a](https://e.com/a.png)\n\n- ![b](b.png) 文字\n\n[not](https://e.com/c.png)\n"
    assert images(md) == ["https://e.com/a.png", "b.png"]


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


def test_plain_text_keeps_inline_markup_words_together() -> None:
    html, _ = render_body("支援**多語言**介面與 `code`。\n\n- a\n- b\n")
    assert plain_text(html) == "支援多語言介面與 code。 a b"
    assert plain_text("<ul><li>a</li><li>b</li></ul><p>c<br />d</p><h3>e</h3>") == "a b c d e"


def test_plain_text_unescapes_and_keeps_the_whole_article() -> None:
    assert plain_text("<p>a &amp; &lt;b&gt;</p>\n<p>c</p>") == "a & <b> c"
    assert plain_text("<p>" + "x" * 20_000 + "</p><p>結尾</p>").endswith("x 結尾")


def test_articles_are_sorted_newest_first_then_by_repo(tmp_path: Path, vocab: Vocab) -> None:
    def article(repo: str, day: str) -> Article:
        text = GOOD.replace("o/demo", repo).replace("2026-11-25", day)
        return validate(parse_front_matter(text), repo, vocab)

    articles = [
        article("b/x", "2026-11-25"),
        article("old/x", "2026-11-01"),
        article("C/x", "2026-11-25"),
        article("a/x", "2026-11-25"),
    ]
    write_data(tmp_path, SiteData(articles, vocab, {}, "zh-TW", "Asia/Taipei", NOW))
    items = read(tmp_path / "articles.json")["items"]
    assert [i["repo"] for i in items] == ["a/x", "b/x", "C/x", "old/x"]


def test_site_data_files(tmp_path: Path, vocab: Vocab) -> None:
    older = GOOD.replace("o/demo", "o/older").replace("2026-11-25", "2026-11-01")
    older = older.replace("rating: 推薦", "rating: 必備").replace("beta]", "ai]")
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
        tracked={"o/older": "O/Older"},
        trending={"o/demo": (("daily", "all"), ("weekly", "go"))},
        trending_date="2026-11-24",
        starstrata_url="https://s.example/",
    )
    write_data(tmp_path / "out", data)
    items = read(tmp_path / "out/articles.json")["items"]
    assert [i["repo"] for i in items] == ["o/demo", "o/older"]
    assert [(i["starstrata_repo"], i["trending"]) for i in items] == [
        (None, True),
        ("O/Older", False),
    ]
    assert [i["trending_boards"] for i in items] == [[["daily", "all"], ["weekly", "go"]], []]
    assert all("text" not in i for i in items), "內文只放在 search.json"
    search = read(tmp_path / "out/search.json")["items"]
    assert [i["repo"] for i in search] == ["o/demo", "o/older"]
    assert search[0]["text"].startswith("📌 項目簡介 <script>alert(1)</script> 與 外部連結")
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
        "trending_date": "2026-11-24",
    }
    tags = read(tmp_path / "out/tags.json")
    assert [r["key"] for r in tags["ratings"]] == ["must", "rec", "ref", "watch"]
    assert set(tags["ratings"][0]) == {"key", "label", "label_en", "desc", "desc_en"}
    assert set(tags["sources"][0]) == {"key", "label", "label_en"}
    lang = tags["categories"][0]
    assert lang["key"] == "lang" and lang["required"] is True
    counts = {t["tag"]: t["count"] for c in tags["categories"] for t in c["tags"]}
    assert (counts["python"], counts["beta"], counts["ai"], counts["javascript"]) == (2, 1, 1, 0)
    assert set(lang["tags"][0]) == {"tag", "desc", "desc_en", "count"}


def test_repo_meta_at_is_the_latest_time(tmp_path: Path, vocab: Vocab) -> None:
    files = {"o/demo.md": GOOD, "p/demo.md": GOOD.replace("repo: o/demo", "repo: p/demo")}
    meta = {
        "o/demo": {"fetched_at": "2026-11-25T01:00:00+08:00"},
        "p/demo": {"fetched_at": "2026-11-24T23:00:00+00:00"},
    }
    assert build(tmp_path, vocab, files, meta) == []
    assert read(tmp_path / "out/meta.json")["repo_meta_at"] == "2026-11-24T23:00:00+00:00"


def test_empty_site(tmp_path: Path, vocab: Vocab) -> None:
    write_data(tmp_path, SiteData([], vocab, {}, "zh-TW", "Asia/Taipei", NOW))
    meta = read(tmp_path / "meta.json")
    assert meta["count"] == 0 and meta["latest"] is None and meta["repo_meta_at"] is None
    assert read(tmp_path / "articles.json") == {"items": []}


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
