"""文章內文的 Markdown 轉 HTML。"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token

# web/index.html 與 app.js 裡全小寫的 id。段落 id 一律小寫，不能與它們相同；測試檢查清單完整。
RESERVED_IDS = frozenset({"filters", "live", "main", "q", "subnav", "tabs", "view"})

_TABLE_OPEN = '<table class="md-table">'
# 區塊標籤換成空白，行內標籤直接去掉：「支援**多語言**介面」要能用「多語言介面」搜到。
_BLOCK_TAG = re.compile(
    r"</?(?:p|li|h[1-6]|td|th|pre|br|hr|tr|blockquote|table|ul|ol|div)\b[^>]*>", re.I
)


@dataclass(frozen=True)
class TocEntry:
    id: str
    text: str


def _markdown() -> MarkdownIt:
    # html 必須關閉：前端不經跳脫就把轉出的 HTML 放進頁面。
    options = {"html": False, "linkify": False, "typographer": False}
    return MarkdownIt("commonmark", options).enable("table")


def slugify(text: str, used: set[str]) -> str:
    """段落 id：去掉開頭的 emoji 與符號，重複或在 RESERVED_IDS 裡時加 -2、-3。

    會把結果加進 used。
    """
    text = re.sub(r"^\W+", "", text)
    base = re.sub(r"[^\w-]+", "-", text.strip().lower()).strip("-") or "section"
    slug, k = base, 2
    while slug in used or slug in RESERVED_IDS:
        slug, k = f"{base}-{k}", k + 1
    used.add(slug)
    return slug


def _inline_text(token: Token) -> str:
    text = "".join(c.content for c in token.children or [] if c.type in ("text", "code_inline"))
    return text.strip()


def _external(href: str) -> bool:
    parts = urlsplit(href)
    return parts.scheme.lower() in ("http", "https") or (not parts.scheme and bool(parts.netloc))


def images(md_text: str) -> list[str]:
    """內文裡所有圖片的網址。"""
    return [
        str(child.attrGet("src"))
        for tok in _markdown().parse(md_text)
        if tok.type == "inline"
        for child in tok.children or []
        if child.type == "image"
    ]


def valid_link(href: str) -> bool:
    """文章由 hash 路由顯示，檔案相對路徑會指向網站目錄。"""
    if any(c.isspace() for c in href):
        return False
    if href.startswith("#"):
        return True
    try:
        parts = urlsplit(href)
        # urlsplit 到讀取 port 時才檢查格式與範圍。
        _ = parts.port
    except ValueError:
        return False
    if parts.scheme and parts.scheme not in ("http", "https"):
        return True
    if not parts.hostname:
        return False
    # Markdown 解析器會把主機名稱中的空白轉成 %20。
    return not any(c.isspace() for c in unquote(parts.hostname))


def malformed_links(md_text: str) -> list[str]:
    """內文裡格式錯誤或使用相對路徑的連結。"""
    found = []
    for tok in _markdown().parse(md_text):
        for child in tok.children or []:
            if child.type == "link_open":
                href = str(child.attrGet("href") or "")
                if not valid_link(href):
                    found.append(href)
    return found


def render_body(md_text: str) -> tuple[str, list[TocEntry]]:
    """回傳 (HTML, 目錄)。

    第一個 # 標題（在其他標題之前）不輸出，由頁面 h1 顯示；其餘內文標題維持自身層級，
    次要 # 下移為 h2。每個 ## 產生 id 與目錄項目。外部連結另開分頁，表格包一層可水平捲動的 div。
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
            if tok.tag == "h1":
                tok.tag = "h2"
        if tok.type == "inline":
            for child in tok.children or []:
                if child.type == "link_open" and _external(str(child.attrGet("href") or "")):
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
    """HTML 轉成單行純文字。"""
    text = re.sub(r"<[^>]+>", "", _BLOCK_TAG.sub(" ", body_html))
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()
