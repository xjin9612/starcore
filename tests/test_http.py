from __future__ import annotations

import http.client
import io
import traceback
import urllib.error
import urllib.request
from email.message import Message
from typing import Any

import pytest

from starcore.http import (
    TIMEOUT_SECONDS,
    Request,
    Response,
    TransportError,
    post_json,
    send,
    urllib_transport,
)


class Fake:
    """依序回傳 replies 的 transport；元素是 TransportError 時丟出。"""

    def __init__(self, *replies: Response | TransportError) -> None:
        self.replies = list(replies)
        self.requests: list[Request] = []

    def __call__(self, request: Request) -> Response:
        self.requests.append(request)
        reply = self.replies.pop(0)
        if isinstance(reply, TransportError):
            raise reply
        return reply


def test_retries_connection_errors_and_5xx() -> None:
    sleeps: list[float] = []
    fake = Fake(TransportError("timeout"), Response(502, b""), Response(200, b"{}"))
    assert send(fake, Request("GET", "https://x"), sleep=sleeps.append).status == 200
    assert sleeps == [1, 2] and len(fake.requests) == 3


def test_retries_two_connection_errors() -> None:
    sleeps: list[float] = []
    fake = Fake(TransportError("timeout"), TransportError("timeout"), Response(200, b"{}"))
    assert send(fake, Request("GET", "https://x"), sleep=sleeps.append).status == 200
    assert sleeps == [1, 2] and len(fake.requests) == 3


def test_gives_up_after_three_attempts() -> None:
    fake = Fake(Response(500, b""), Response(503, b""), Response(504, b"x"))
    assert send(fake, Request("GET", "https://x"), sleep=lambda _: None) == Response(504, b"x")
    errors = Fake(*[TransportError("ConnectionResetError")] * 3)
    with pytest.raises(TransportError):
        send(errors, Request("GET", "https://x"), sleep=lambda _: None)


def test_4xx_is_not_retried() -> None:
    fake = Fake(Response(403, b""))
    assert send(fake, Request("GET", "https://x"), sleep=lambda _: None).status == 403
    assert len(fake.requests) == 1


def test_post_json() -> None:
    request = post_json("https://x", {"a": "中"}, {"Authorization": "t"})
    assert request.body == '{"a": "中"}'.encode()
    assert request.headers == {"Content-Type": "application/json", "Authorization": "t"}


TOKEN_URL = "https://api.example/botSECRET/send"


class FakeBody(io.BytesIO):
    """urlopen 回傳的回應：可用 with，read 失敗時丟出 error。"""

    def __init__(self, body: bytes, status: int = 200, error: Exception | None = None) -> None:
        super().__init__(body)
        self.status = status
        self.error = error

    def read(self, size: int | None = -1) -> bytes:
        if self.error:
            raise self.error
        return super().read(size)


def http_error(code: int, body: FakeBody) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(TOKEN_URL, code, "x", Message(), body)


def install(monkeypatch: pytest.MonkeyPatch, result: Any) -> list[urllib.request.Request]:
    calls: list[urllib.request.Request] = []

    def urlopen(req: urllib.request.Request, timeout: float) -> Any:
        calls.append(req)
        assert timeout == TIMEOUT_SECONDS
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    return calls


def test_urllib_transport_sends_the_request(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = install(monkeypatch, FakeBody(b"ok", 201))
    request = Request("POST", "https://x/y", {"Authorization": "t"}, b"body")
    assert urllib_transport(request) == Response(201, b"ok")
    sent = calls[0]
    assert (sent.full_url, sent.get_method(), sent.data) == ("https://x/y", "POST", b"body")
    assert sent.get_header("Authorization") == "t"


def test_urllib_transport_returns_http_errors_as_responses(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    install(monkeypatch, http_error(404, FakeBody(b"missing")))
    assert urllib_transport(Request("GET", TOKEN_URL)) == Response(404, b"missing")


@pytest.mark.parametrize(
    "error",
    [
        urllib.error.URLError(f"cannot reach {TOKEN_URL}"),
        TimeoutError(f"timed out: {TOKEN_URL}"),
        http.client.RemoteDisconnected(TOKEN_URL),
        http_error(502, FakeBody(b"", error=ConnectionResetError(TOKEN_URL))),
    ],
    ids=["url", "timeout", "disconnected", "body-read"],
)
def test_transport_errors_do_not_carry_the_url(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    install(monkeypatch, error)
    with pytest.raises(TransportError) as e:
        urllib_transport(Request("GET", TOKEN_URL))
    assert "SECRET" not in str(e.value)
    assert e.value.__cause__ is None and e.value.__suppress_context__
    assert "SECRET" not in "".join(traceback.format_exception(e.value))
