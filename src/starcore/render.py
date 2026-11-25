"""文章內文的 Markdown 轉 HTML。"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass

from markdown_it import MarkdownIt
from markdown_it.token import Token

# articles.json 的 text 欄位上限（字元），給前端搜尋用。
TEXT_MAX = 4000

_TABLE_OPEN = '<table class="md-table">'


@dataclass(frozen=True)
class TocEntry:
    id: str
    text: str


def _markdown() -> MarkdownIt:
    # html 關閉：文章裡的 HTML 標籤只會顯示成文字。
    options = {"html": False, "linkify": False, "typographer": False}
    return MarkdownIt("commonmark", options).enable("table")


def slugify(text: str, used: set[str]) -> str:
    """段落 id：去掉開頭的 emoji 與符號，重複時加 -2、-3。會把結果加進 used。"""
    text = re.sub(r"^\W+", "", text)
    base = re.sub(r"[^\w-]+", "-", text.strip().lower()).strip("-") or "section"
    slug, k = base, 2
    while slug in used:
        slug, k = f"{base}-{k}", k + 1
    used.add(slug)
    return slug


def _inline_text(token: Token) -> str:
    return "".join(c.content for c in token.children or [] if c.type in ("text", "code_inline"))


def render_body(md_text: str) -> tuple[str, list[TocEntry]]:
    """回傳 (HTML, 目錄)。

    第一個 # 標題（在其他標題之前）不輸出，由頁面顯示；其餘標題下移一級，## 成為 h3。
    每個 ## 產生 id 與目錄項目。外部連結另開分頁，表格包一層可水平捲動的 div。
    """
    md = _markdown()
    tokens = md.parse(md_text)
    out: list[Token] = []
    toc: list[TocEntry] = []
    used: set[str] = set()
    seen_heading = skip = False
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag == "h1" and not seen_heading:
            seen_heading = skip = True
            continue
        if skip:
            if tok.type == "heading_close":
                skip = False
            continue
        if tok.type in ("heading_open", "heading_close"):
            if tok.type == "heading_open":
                seen_heading = True
                if tok.tag == "h2":
                    text = _inline_text(tokens[i + 1])
                    slug = slugify(text, used)
                    tok.attrSet("id", slug)
                    toc.append(TocEntry(slug, text))
            tok.tag = f"h{min(int(tok.tag[1]) + 1, 6)}"
        if tok.type == "inline":
            for child in tok.children or []:
                href = str(child.attrGet("href") or "")
                if child.type == "link_open" and href.startswith(("http://", "https://")):
                    child.attrSet("target", "_blank")
                    child.attrSet("rel", "noopener noreferrer")
        if tok.type == "table_open":
            tok.attrSet("class", "md-table")
        out.append(tok)
    body = md.renderer.render(out, md.options, {})
    # 原始 HTML 已關閉，文章文字裡的 <table> 會被跳脫，這裡的取代只會碰到真正的表格。
    body = body.replace(_TABLE_OPEN, '<div class="md-table-wrap">' + _TABLE_OPEN)
    body = body.replace("</table>", "</table></div>")
    return body, toc


def plain_text(body_html: str) -> str:
    """HTML 轉成單行純文字，截斷到 TEXT_MAX 字元。"""
    text = html.unescape(re.sub(r"<[^>]+>", " ", body_html))
    return re.sub(r"\s+", " ", text).strip()[:TEXT_MAX]
