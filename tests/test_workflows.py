"""workflow 的 commit 步驟。"""

from __future__ import annotations

from pathlib import Path

SITE = Path(__file__).parent.parent / ".github" / "workflows" / "site.yml"


def test_push_tolerates_uncommitted_changes() -> None:
    """工作區有未 commit 的變動時，沒有 --autostash 的 git pull --rebase 會失敗。"""
    pulls = [line for line in SITE.read_text(encoding="utf-8").splitlines() if "git pull" in line]
    assert pulls
    assert all("--rebase --autostash" in line for line in pulls)
