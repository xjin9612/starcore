"""產生靜態網站：複製 web/ 與品牌資產，填入 index.html，寫入 data/。"""

from __future__ import annotations

import shutil
from collections.abc import Sequence
from pathlib import Path

from starcore.build import SiteData, write_data
from starcore.config import Config
from starcore.site_page import fill_index


class SiteError(Exception):
    pass


def _reset(out: Path) -> None:
    """清空輸出目錄。只清空空目錄或先前產生的網站（有 index.html 與 data/），避免誤刪其他檔案。"""
    if out.exists():
        if not out.is_dir():
            raise SiteError(f"輸出位置 {out} 不是目錄")
        previous = (out / "index.html").is_file() and (out / "data").is_dir()
        if any(out.iterdir()) and not previous:
            raise SiteError(f"輸出目錄 {out} 不是空的，也不是先前產生的網站，不清空")
        shutil.rmtree(out)
    out.mkdir(parents=True)


def build_site(
    out: Path,
    web: Path,
    assets: Sequence[Path],
    cfg: Config,
    data: SiteData,
    repo: str | None,
) -> None:
    """repo 是頁尾 GitHub 連結的 owner/name，None 表示不顯示。assets 複製到網站根目錄。"""
    index = web / "index.html"
    if not index.is_file():
        raise SiteError(f"找不到 {index}")
    missing = [str(p) for p in assets if not p.is_file()]
    if missing:
        raise SiteError(f"找不到 {', '.join(missing)}")
    _reset(out)
    for path in web.iterdir():
        if path.is_file() and path.name != "index.html":
            shutil.copyfile(path, out / path.name)
    for path in assets:
        shutil.copyfile(path, out / path.name)
    filled = fill_index(index.read_text(encoding="utf-8"), cfg, repo)
    (out / "index.html").write_text(filled, encoding="utf-8")
    write_data(out / "data", data)
