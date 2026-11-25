"""tools/sync_skill.py 的測試。"""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from tests.scripts import load_script

ROOT = Path(__file__).resolve().parent.parent


def test_skill_sync_replaces_only_marked_blocks() -> None:
    sync = load_script(ROOT / "tools" / "sync_skill.py")
    vocab = tomllib.loads((ROOT / "tags.toml").read_text(encoding="utf-8"))
    text = "前\n<!-- sync:start ratings -->\n舊\n<!-- sync:end ratings -->\n後\n"
    text += "<!-- sync:start sources -->\n<!-- sync:end sources -->\n"
    text += "<!-- sync:start tags -->\n<!-- sync:end tags -->\n"
    new = sync.render(text, vocab)
    assert new.startswith("前\n<!-- sync:start ratings -->\n## 推薦程度") and "舊" not in new
    assert "\n後\n" in new and "| `multi-lang` | 多語言／語言無關 |" in new
    assert sync.render(new, vocab) == new
    vocab["sources"].append({"key": "x", "label": "朋友", "label_en": "Friend"})
    assert "社群、starstrata、其他、朋友。" in sync.render(new, vocab)
    with pytest.raises(SystemExit, match="sync:start/end tags"):
        sync.render(text.replace("tags -->", "t -->"), vocab)


def test_skill_is_in_sync_with_tags_toml() -> None:
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "sync_skill.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stderr
