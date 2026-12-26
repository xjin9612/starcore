"""以 node 執行 web/ 的函式，不開瀏覽器。"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

SHELL = Path(__file__).resolve().parent.parent / "web" / "shared" / "shell.js"
_SNIPPET = (
    "global.window = {}; require(process.argv[1]);"
    " const [text, term] = JSON.parse(process.argv[2]);"
    " process.stdout.write(JSON.stringify(window.StrataUI.snippet(text, [term])));"
)
# 沒有配對的代理字元，瀏覽器顯示成「�」。
_LONE = re.compile(r"[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # 片段從符合處往前 24 個 UTF-16 單位開始，長 90。
        ("📌" + "x" * 23 + "程式", "…📌" + "x" * 23 + "<mark>程式</mark>"),
        ("📌" + "x" * 22 + "程式", "📌" + "x" * 22 + "<mark>程式</mark>"),
        ("程式" + "y" * 87 + "🔗 z", "<mark>程式</mark>" + "y" * 87),
        ("程式" + "y" * 86 + "🔗 z", "<mark>程式</mark>" + "y" * 86 + "🔗"),
    ],
    ids=["start-inside", "start-before", "end-inside", "end-after"],
)
def test_search_snippet_does_not_split_an_emoji(text: str, expected: str) -> None:
    node = shutil.which("node")
    if node is None:
        pytest.fail("找不到 node；web/ 的測試需要 Node.js，見 docs/DEVELOPMENT.md")
    text = "前" * 5 + text if expected.startswith("…") else text
    result = subprocess.run(
        [node, "-e", _SNIPPET, str(SHELL), json.dumps([text, "程式"])],
        capture_output=True,
        text=True,
        check=True,
    )
    html = json.loads(result.stdout)
    assert not _LONE.search(html) and html == expected
