"""最小的 HTTP client：標準函式庫的 urllib，加上可替換的 transport 供測試使用。"""

from __future__ import annotations

import http.client
import json
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

TIMEOUT_SECONDS = 30.0
# 連線錯誤與 5xx 的最多嘗試次數；重試間隔依序為 1、2 秒。
MAX_ATTEMPTS = 3


@dataclass(frozen=True)
class Request:
    method: str
    url: str
    headers: Mapping[str, str] = field(default_factory=dict)
    body: bytes | None = None


@dataclass(frozen=True)
class Response:
    status: int
    body: bytes

    def json(self) -> Any:
        """回應不是 JSON 時丟出 ValueError。"""
        return json.loads(self.body)


class TransportError(Exception):
    """連線失敗或逾時。訊息只含例外類型，不含網址（網址可能帶 token）。"""


type Transport = Callable[[Request], Response]


def urllib_transport(request: Request) -> Response:
    req = urllib.request.Request(
        request.url, data=request.body, headers=dict(request.headers), method=request.method
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            return Response(resp.status, resp.read())
    except urllib.error.HTTPError as e:
        try:
            return Response(e.code, e.read())
        except (OSError, ValueError, http.client.HTTPException) as read_error:
            raise TransportError(type(read_error).__name__) from None
    except (OSError, ValueError, http.client.HTTPException) as e:
        raise TransportError(type(e).__name__) from None


def send(
    transport: Transport,
    request: Request,
    *,
    sleep: Callable[[float], None] = time.sleep,
) -> Response:
    """發送請求，連線錯誤與 5xx 重試。重試用完時回傳最後的回應或丟出 TransportError。

    只用於可安全重送的請求；Telegram 的 sendMessage 另有自己的重試規則。
    """
    for attempt in range(MAX_ATTEMPTS):
        last = attempt + 1 == MAX_ATTEMPTS
        try:
            response = transport(request)
        except TransportError:
            if last:
                raise
            sleep(2**attempt)
            continue
        if response.status >= 500 and not last:
            sleep(2**attempt)
            continue
        return response
    raise AssertionError("unreachable")


def post_json(url: str, payload: Any, headers: Mapping[str, str] | None = None) -> Request:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return Request("POST", url, {"Content-Type": "application/json"} | dict(headers or {}), body)
