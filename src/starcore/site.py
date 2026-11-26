"""產生靜態網站：複製 web/ 與品牌資產，填入 index.html，寫入 data/。"""

from __future__ import annotations

import shutil
import tempfile
from collections.abc import Callable, Sequence
from pathlib import Path

from starcore.build import SiteData, write_data
from starcore.config import Config
from starcore.site_page import fill_index


class SiteError(Exception):
    pass


# 產生的網站根目錄放這個空檔。只有空目錄或有這個檔的目錄會被整個換掉。
MARKER = ".starcore-site"


def _overlaps(a: Path, b: Path) -> bool:
    a, b = a.resolve(), b.resolve()
    return a == b or a in b.parents or b in a.parents


def _check_out(out: Path, sources: Sequence[Path]) -> None:
    for src in sources:
        if _overlaps(out, src):
            raise SiteError(f"輸出目錄 {out} 不可與 {src} 重疊")
    if out.is_symlink() or (out.exists() and not out.is_dir()):
        raise SiteError(f"輸出位置 {out} 不是目錄")
    if out.is_dir() and any(out.iterdir()) and not (out / MARKER).is_file():
        raise SiteError(
            f"輸出目錄 {out} 不是空的，也不是 starcore 產生的網站（沒有 {MARKER}），不清空"
        )


def build_site(
    out: Path,
    web: Path,
    assets: Sequence[Path],
    cfg: Config,
    data: SiteData,
    repo: str | None,
    *,
    sources: Sequence[Path] = (),
) -> None:
    """產生網站並取代 out。失敗時 out 維持原樣。

    out 必須不存在、是空目錄或先前產生的網站，且不可與 web、assets 的目錄、sources 重疊。
    repo 是頁尾 GitHub 連結的 owner/name，None 表示不顯示。assets 複製到網站根目錄。
    """
    index = web / "index.html"
    if not index.is_file():
        raise SiteError(f"找不到 {index}")
    missing = [str(p) for p in assets if not p.is_file()]
    if missing:
        raise SiteError(f"找不到 {', '.join(missing)}")
    _check_out(out, [web, *(p.parent for p in assets), *sources])
    tmp: Path | None = None
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(prefix=f".{out.name}-", dir=out.parent))
        tmp.chmod(0o755)
        shutil.copytree(web, tmp, dirs_exist_ok=True, ignore=_skip_index(web))
        for path in assets:
            shutil.copyfile(path, tmp / path.name)
        filled = fill_index(index.read_text(encoding="utf-8"), cfg, repo)
        (tmp / "index.html").write_text(filled, encoding="utf-8")
        write_data(tmp / "data", data)
        (tmp / MARKER).touch()
        if out.exists():
            shutil.rmtree(out)
        tmp.rename(out)
    except (OSError, UnicodeDecodeError) as e:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)
        raise SiteError(f"無法產生網站：{e}") from None


def _skip_index(web: Path) -> Callable[[str, list[str]], list[str]]:
    """copytree 的 ignore：只略過 web 根目錄的 index.html，它另外填入內容後寫出。"""

    def ignore(directory: str, names: list[str]) -> list[str]:
        return ["index.html"] if Path(directory) == web else []

    return ignore
