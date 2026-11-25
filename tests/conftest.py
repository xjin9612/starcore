"""所有測試共用的設定。"""

from __future__ import annotations

import urllib.request
from typing import Any

import pytest


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """測試不連網路：真的發出 HTTP 請求時讓測試失敗。"""

    def refuse(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("測試不可以連網路；請用假的 transport")

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
