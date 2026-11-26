"""tools/sync_skill.py 的測試。"""

from __future__ import annotations

import dataclasses
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

from starcore.vocab import Rating, load_vocab
from tests.scripts import load_script

ROOT = Path(__file__).resolve().parent.parent
BLOCKS = "".join(
    f"<!-- sync:start {name} -->\n舊\n<!-- sync:end {name} -->\n"
    for name in ("ratings", "sources", "tags")
)


@pytest.fixture
def sync() -> ModuleType:
    return load_script(ROOT / "tools" / "sync_skill.py")


def test_render_replaces_only_marked_blocks(sync: ModuleType) -> None:
    vocab = load_vocab(ROOT / "tags.toml")
    text = "前\n" + BLOCKS + "後\n"
    new = sync.render(text, vocab)
    assert new.startswith("前\n<!-- sync:start ratings -->\n## 推薦程度") and "舊" not in new
    assert new.endswith("<!-- sync:end tags -->\n後\n")
    assert "| `multi-lang` | 多語言／語言無關 |" in new and "每篇 3 到 5 個標籤" in new
    assert sync.render(new, vocab) == new
    with pytest.raises(SystemExit, match="sync:start/end tags"):
        sync.render(text.replace("tags -->", "t -->"), vocab)


def test_render_follows_the_vocabulary(sync: ModuleType) -> None:
    vocab = load_vocab(ROOT / "tags.toml")
    extra = Rating("new", "新級", "New", "a|b", "a|b")
    vocab = dataclasses.replace(vocab, ratings=(*vocab.ratings, extra))
    new = sync.render(BLOCKS, vocab)
    assert "| 新級 | a\\|b |" in new and "四選一" not in new


@pytest.fixture
def workspace(tmp_path: Path, sync: ModuleType, monkeypatch: pytest.MonkeyPatch) -> Path:
    shutil.copyfile(ROOT / "tags.toml", tmp_path / "tags.toml")
    (tmp_path / "SKILL.md").write_text("前\n" + BLOCKS, encoding="utf-8")
    monkeypatch.setattr(sync, "ROOT", tmp_path)
    monkeypatch.setattr(sync, "TAGS", tmp_path / "tags.toml")
    monkeypatch.setattr(sync, "SKILL", tmp_path / "SKILL.md")
    return tmp_path


def test_check_reports_difference_without_writing(sync: ModuleType, workspace: Path) -> None:
    before = (workspace / "SKILL.md").read_text(encoding="utf-8")
    assert sync.main(["--check"]) == 1
    assert (workspace / "SKILL.md").read_text(encoding="utf-8") == before


def test_update_writes_then_check_passes(sync: ModuleType, workspace: Path) -> None:
    assert sync.main([]) == 0
    assert "## 推薦程度" in (workspace / "SKILL.md").read_text(encoding="utf-8")
    assert sync.main(["--check"]) == 0


def test_invalid_tags_toml_exits_2(
    sync: ModuleType, workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (workspace / "tags.toml").write_text("ratings = []\n", encoding="utf-8")
    assert sync.main(["--check"]) == 2
    assert "ratings 必須是非空的表格陣列" in capsys.readouterr().err


def test_unknown_option_is_rejected(sync: ModuleType, workspace: Path) -> None:
    before = (workspace / "SKILL.md").read_text(encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        sync.main(["--chekc"])
    assert e.value.code == 2
    assert (workspace / "SKILL.md").read_text(encoding="utf-8") == before


def test_skill_is_in_sync_with_tags_toml() -> None:
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "sync_skill.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stderr
