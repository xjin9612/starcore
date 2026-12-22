"""tools/sync_skill.py 的測試。"""

from __future__ import annotations

import dataclasses
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from starcore.vocab import Rating, Source, load_vocab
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
    rating = Rating("new", "新級", "New", "a|b", "a|b")
    source = Source("blog", "部落格", "Blog")
    status = next(c for c in vocab.categories if c.key == "status")
    categories = tuple(
        dataclasses.replace(c, label="穩定度") if c is status else c for c in vocab.categories
    )
    vocab = dataclasses.replace(
        vocab,
        ratings=(*vocab.ratings, rating),
        sources=(*vocab.sources, source),
        categories=categories,
    )
    new = sync.render(BLOCKS, vocab)
    assert "| 新級 | a\\|b |" in new
    assert "欄位 `source` 擇一：社群、starstrata、其他、部落格。" in new
    assert "4. 還不穩定時才加「穩定度」標籤" in new and "專案狀態" not in new
    assert "5. 「Trending」與「已封存」由網站自動判斷" in new


def test_status_rule_is_omitted_without_status_category(sync: ModuleType) -> None:
    vocab = load_vocab(ROOT / "tags.toml")
    categories = tuple(c for c in vocab.categories if c.key != "status")
    new = sync.render(BLOCKS, dataclasses.replace(vocab, categories=categories))
    assert "還不穩定時才加" not in new and "4. 「Trending」與「已封存」" in new


def test_rules_name_categories_and_owner_only_tags(sync: ModuleType) -> None:
    vocab = load_vocab(ROOT / "tags.toml")
    new = sync.render(BLOCKS, vocab)
    assert "3. 組合：「程式語言 & 框架」 + 「項目類型」 + 其他（選填）。" in new
    assert "6. `favorites`、`tested` 只在使用者明確指定時才加。" in new
    kept = tuple(
        dataclasses.replace(c, tags=tuple(t for t in c.tags if t.tag != "tested"))
        for c in vocab.categories
        if c.key != "type"
    )
    new = sync.render(BLOCKS, dataclasses.replace(vocab, categories=kept))
    assert "3. 組合：「程式語言 & 框架」 + 其他（選填）。" in new
    assert "6. `favorites` 只在使用者明確指定時才加。" in new and "`tested` 只在" not in new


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


@pytest.mark.parametrize("mode", ["read", "write"])
def test_unreadable_or_unwritable_skill_exits_2(
    sync: ModuleType,
    workspace: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    mode: str,
) -> None:
    original = getattr(Path, f"{mode}_text")

    def broken(self: Path, *args: Any, **kwargs: Any) -> Any:
        if self.name == "SKILL.md":
            raise PermissionError("denied")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, f"{mode}_text", broken)
    assert sync.main([]) == 2
    action = "讀取" if mode == "read" else "寫入"
    assert f"無法{action} {workspace / 'SKILL.md'}：denied" in capsys.readouterr().err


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
