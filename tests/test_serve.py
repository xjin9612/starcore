"""tools/serve.py 的測試。"""

from __future__ import annotations

import http.client
import importlib.util
import threading
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load() -> ModuleType:
    path = ROOT / "tools" / "serve.py"
    spec = importlib.util.spec_from_file_location("serve", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def port(tmp_path: Path) -> Iterator[int]:
    site, web = tmp_path / "site", tmp_path / "web"
    for d, name in [(site, "built"), (web, "source")]:
        (d / "data").mkdir(parents=True)
        (d / "app.js").write_text(name, encoding="utf-8")
        (d / "index.html").write_text(name, encoding="utf-8")
    (site / "data" / "meta.json").write_text("built", encoding="utf-8")
    (site / "only-built.js").write_text("built", encoding="utf-8")
    server = _load().make_server(site, web, 0, "127.0.0.1")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server.server_port
    server.shutdown()
    server.server_close()


def _get(port: int, path: str) -> str:
    # conftest 讓 urlopen 一律失敗；這裡只連本機的測試伺服器，直接用 http.client
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request("GET", path)
        r = conn.getresponse()
        assert r.getheader("Cache-Control") == "no-cache"
        return r.read().decode()
    finally:
        conn.close()


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/app.js", "source"),
        ("/app.js?v=1", "source"),
        ("/", "built"),
        ("/index.html", "built"),
        ("/data/meta.json", "built"),
        ("/only-built.js", "built"),
    ],
)
def test_web_files_come_from_source(port: int, path: str, expected: str) -> None:
    assert _get(port, path) == expected
