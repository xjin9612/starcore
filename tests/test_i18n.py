"""web/i18n.js 的語言檔檢查：兩種語言的 key 與變數一致，程式用到的 key 都存在。"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parent.parent / "web"
_LOAD = (
    "global.window = {}; require(process.argv[1]);"
    " process.stdout.write(JSON.stringify(window.I18N));"
)


@pytest.fixture(scope="module")
def dicts() -> dict[str, dict[str, str]]:
    node = shutil.which("node")
    if node is None:
        pytest.fail("找不到 node；web/ 的測試需要 Node.js，見 docs/DEVELOPMENT.md")
    result = subprocess.run(
        [node, "-e", _LOAD, str(WEB / "i18n.js")], capture_output=True, text=True, check=True
    )
    loaded: dict[str, dict[str, str]] = json.loads(result.stdout)
    return loaded


def test_languages_have_same_keys_and_variables(dicts: dict[str, dict[str, str]]) -> None:
    zh, en = dicts["zh-TW"], dicts["en"]
    assert set(zh) == set(en)
    variables = {k: set(re.findall(r"\{(\w+)\}", v)) for k, v in zh.items()}
    assert {k: set(re.findall(r"\{(\w+)\}", v)) for k, v in en.items()} == variables


# app.js 以 t('<前綴>' + 變數) 組出的 key，regex 看不到，逐一列出。
DYNAMIC_KEYS = {
    "period.": {"period.daily", "period.weekly", "period.monthly"},
    "route.": {"route.list", "route.tags"},
    "sort.": {"sort.new", "sort.rating", "sort.stars"},
    "summary.by.": {"summary.by.new", "summary.by.rating", "summary.by.stars"},
    "theme.": {"theme.auto", "theme.light", "theme.dark"},
    "view.": {"view.cards", "view.list"},
}


def used_keys() -> set[str]:
    app = (
        (WEB / "app.js").read_text(encoding="utf-8")
        + "\n"
        + (WEB / "shared" / "shell.js").read_text(encoding="utf-8")
    )
    html = (WEB / "index.html").read_text(encoding="utf-8")
    prefixes = set(re.findall(r"\bt\('([\w.]+)'\s*\+", app))
    assert prefixes == set(DYNAMIC_KEYS), "app.js 組 key 的前綴有變，更新 DYNAMIC_KEYS"
    used = set(re.findall(r"\bt\('([\w.]+)'[,)]", app))
    for a, b in re.findall(r"\bt\([^()]*\?\s*'([\w.]+)'\s*:\s*'([\w.]+)'", app):
        used.update((a, b))
    used |= set(re.findall(r"data-i18n(?:-aria|-placeholder|-title)?=\"([\w.]+)\"", html))
    for keys in DYNAMIC_KEYS.values():
        used |= keys
    return used


def test_keys_used_by_the_page_exist(dicts: dict[str, dict[str, str]]) -> None:
    used = used_keys()
    assert sorted(used - set(dicts["zh-TW"])) == []


def test_every_key_is_used(dicts: dict[str, dict[str, str]]) -> None:
    assert sorted(set(dicts["zh-TW"]) - used_keys()) == []
