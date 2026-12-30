"""site.py 的 build_site 測試。"""

from __future__ import annotations

import shutil
import stat
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from starcore import site
from starcore.build import SiteData
from starcore.config import Config
from starcore.site import MARKER, SiteError, build_site
from starcore.vocab import load_vocab
from tests.support import TAGS

ROOT = Path(__file__).resolve().parent.parent
CFG = Config("zh-TW", "Asia/Taipei", "", "")


@pytest.fixture
def inputs(tmp_path: Path) -> tuple[Path, list[Path], SiteData]:
    web = tmp_path / "web"
    web.mkdir()
    (web / "index.html").write_text('<html lang="x"><!-- site:meta --></html>', encoding="utf-8")
    (web / "app.js").write_text("app", encoding="utf-8")
    icon = tmp_path / "assets" / "icon.svg"
    icon.parent.mkdir()
    icon.write_text("<svg/>", encoding="utf-8")
    vocab = load_vocab(TAGS)
    data = SiteData([], vocab, {}, "zh-TW", "Asia/Taipei", datetime(2026, 11, 25, tzinfo=UTC))
    return web, [icon], data


def run(out: Path, inputs: tuple[Path, list[Path], SiteData]) -> None:
    web, assets, data = inputs
    build_site(out, web, assets, CFG, data, None)


def snapshot(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def leftovers(out: Path) -> list[str]:
    return [p.name for p in out.parent.iterdir() if p.name.startswith(f".{out.name}-")]


@pytest.fixture
def previous(tmp_path: Path, inputs: tuple[Path, list[Path], SiteData]) -> Path:
    """已經產生過一次網站的輸出目錄，另放一個舊檔。"""
    out = tmp_path / "out"
    run(out, inputs)
    (out / "old.txt").write_text("old", encoding="utf-8")
    return out


def test_failed_rename_restores_the_previous_site(
    previous: Path, inputs: tuple[Path, list[Path], SiteData], monkeypatch: pytest.MonkeyPatch
) -> None:
    before = snapshot(previous)
    rename = Path.rename
    calls = 0

    def flaky(self: Path, target: Any) -> Path:
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("rename failed")
        return rename(self, target)

    monkeypatch.setattr(Path, "rename", flaky)
    with pytest.raises(SiteError, match="rename failed"):
        run(previous, inputs)
    assert snapshot(previous) == before
    assert leftovers(previous) == []


def test_old_site_deletion_failure_keeps_the_new_site(
    previous: Path, inputs: tuple[Path, list[Path], SiteData], monkeypatch: pytest.MonkeyPatch
) -> None:
    def partial(path: Any, ignore_errors: bool = False, **kwargs: Any) -> None:
        (Path(path) / MARKER).unlink(missing_ok=True)
        if not ignore_errors:
            raise OSError("busy")

    monkeypatch.setattr(shutil, "rmtree", partial)
    run(previous, inputs)
    assert (previous / MARKER).is_file() and not (previous / "old.txt").exists()
    monkeypatch.undo()
    run(previous, inputs)
    assert (previous / MARKER).is_file()


@pytest.mark.parametrize("error", [RuntimeError("boom"), KeyboardInterrupt()])
def test_any_exception_removes_the_temporary_directory(
    previous: Path,
    inputs: tuple[Path, list[Path], SiteData],
    monkeypatch: pytest.MonkeyPatch,
    error: BaseException,
) -> None:
    before = snapshot(previous)

    def broken(*args: object) -> None:
        raise error

    monkeypatch.setattr(site, "write_data", broken)
    with pytest.raises(type(error)):
        run(previous, inputs)
    assert snapshot(previous) == before
    assert leftovers(previous) == []


def test_os_error_becomes_site_error(
    tmp_path: Path, inputs: tuple[Path, list[Path], SiteData], monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(*args: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(site, "write_data", broken)
    with pytest.raises(SiteError, match="無法產生網站：disk full"):
        run(tmp_path / "out", inputs)
    assert not (tmp_path / "out").exists() and leftovers(tmp_path / "out") == []


def _chmod_works(path: Path) -> bool:
    path.mkdir()
    path.chmod(0o700)
    return stat.S_IMODE(path.stat().st_mode) == 0o700


def test_site_root_is_world_readable(
    tmp_path: Path, inputs: tuple[Path, list[Path], SiteData]
) -> None:
    if not _chmod_works(tmp_path / "probe"):
        pytest.skip("這個檔案系統的 chmod 沒有作用")
    web = inputs[0]
    web.chmod(0o700)
    try:
        run(tmp_path / "out", inputs)
    finally:
        web.chmod(0o755)
    assert stat.S_IMODE((tmp_path / "out").stat().st_mode) == 0o755
