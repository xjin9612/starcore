"""http.py 的測試。"""

from __future__ import annotations

import pytest

from starcore.http import Request, Response, TransportError, post_json, send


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
