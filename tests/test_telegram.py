"""telegram.py 的測試，與 starstrata 的同名測試對應。"""

from __future__ import annotations

import json
from typing import Any

import pytest

from starcore.http import Request, Response, TransportError
from starcore.telegram import (
    MAX_RETRY_AFTER_SECONDS,
    MESSAGE_INTERVAL_SECONDS,
    TelegramError,
    TelegramSender,
    split_message,
    thread_id,
)
from tests.test_http import Fake

TOKEN = "123456:SECRET-token"


def ok() -> Response:
    return Response(200, b'{"ok": true}')


def sender(fake: Fake, sleeps: list[float] | None = None, **kwargs: Any) -> TelegramSender:
    record = sleeps if sleeps is not None else []
    return TelegramSender(TOKEN, "42", transport=fake, sleep=record.append, **kwargs)


def body(request: Request) -> Any:
    assert request.body is not None
    return json.loads(request.body)


def test_split_keeps_short_message() -> None:
    assert split_message("a\nb", limit=10) == ["a\nb"]


def test_split_on_line_boundaries() -> None:
    assert split_message("aaaa\nbbbb\ncccc", limit=9) == ["aaaa\nbbbb", "cccc"]


def test_split_hard_cuts_overlong_line() -> None:
    assert split_message("x" * 25, limit=10) == ["x" * 10, "x" * 10, "x" * 5]


def test_split_chunks_never_exceed_limit() -> None:
    text = "\n".join("line" * n for n in range(1, 40))
    chunks = split_message(text, limit=50)
    assert all(len(c) <= 50 for c in chunks)
    assert "\n".join(chunks).replace("\n", "") == text.replace("\n", "")


def test_send_posts_html_message() -> None:
    fake = Fake(ok())
    sender(fake).send("<b>hi</b>")
    request = fake.requests[0]
    assert request.url == f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    assert request.method == "POST" and request.headers["Content-Type"] == "application/json"
    assert body(request) == {
        "chat_id": "42",
        "text": "<b>hi</b>",
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }


def test_thread_id_is_sent_with_every_chunk() -> None:
    fake = Fake(ok(), ok())
    sender(fake, thread_id=5).send("\n".join(["a" * 3000, "b" * 3000]))
    bodies = [body(r) for r in fake.requests]
    assert [type(b["message_thread_id"]) for b in bodies] == [int, int]
    assert [b["message_thread_id"] for b in bodies] == [5, 5]


@pytest.mark.parametrize(
    ("value", "expected"), [("", None), ("  ", None), ("5", 5), (" 12 \n", 12), ("1", 1)]
)
def test_thread_id(value: str, expected: int | None) -> None:
    assert thread_id(value) == expected


@pytest.mark.parametrize("value", ["0", "-5", "5.0", "abc", "５", "1 2"])
def test_invalid_thread_id(value: str) -> None:
    with pytest.raises(ValueError, match="TELEGRAM_THREAD_ID 必須是正整數"):
        thread_id(value)


def rate_limited(retry_after: object) -> Response:
    data = {"ok": False, "parameters": {"retry_after": retry_after}}
    return Response(429, json.dumps(data).encode())


@pytest.mark.parametrize("retry_after", [0, 3, MAX_RETRY_AFTER_SECONDS])
def test_rate_limit_is_retried(retry_after: int) -> None:
    sleeps: list[float] = []
    sender(Fake(rate_limited(retry_after), ok()), sleeps).send("x")
    assert sleeps == [retry_after]


@pytest.mark.parametrize("retry_after", [MAX_RETRY_AFTER_SECONDS + 1, 600, -1, True, "3", None])
def test_unusable_rate_limit_fails(retry_after: object) -> None:
    sleeps: list[float] = []
    with pytest.raises(TelegramError, match="429"):
        sender(Fake(rate_limited(retry_after)), sleeps).send("x")
    assert sleeps == []


def test_repeated_rate_limit_fails_after_three_attempts() -> None:
    sleeps: list[float] = []
    with pytest.raises(TelegramError, match="429"):
        sender(Fake(*[rate_limited(1)] * 3), sleeps).send("x")
    assert sleeps == [1, 1]


def test_failed_chunk_stops_the_rest_after_earlier_chunks_were_sent() -> None:
    fake = Fake(ok(), Response(400, b"{}"))
    with pytest.raises(TelegramError):
        sender(fake).send("a" * 4096 + "\n" + "b" * 4096 + "\n" + "c")
    assert len(fake.requests) == 2


def test_errors_do_not_leak_token() -> None:
    errors = Fake(*[TransportError("URLError")] * 3)
    with pytest.raises(TelegramError) as info:
        sender(errors).send("x")
    assert TOKEN not in str(info.value) and info.value.__cause__ is None
    bad = Response(400, b'{"ok": false, "description": "Bad Request: chat not found"}')
    with pytest.raises(TelegramError, match="chat not found") as info2:
        sender(Fake(bad)).send("x")
    assert TOKEN not in str(info2.value)


def test_transport_errors_are_retried() -> None:
    sleeps: list[float] = []
    sender(Fake(TransportError("x"), TransportError("x"), ok()), sleeps).send("x")
    assert sleeps == [1, 2]


def test_server_errors_are_retried_then_fail() -> None:
    sleeps: list[float] = []
    with pytest.raises(TelegramError, match="502"):
        sender(Fake(*[Response(502, b"<html>")] * 3), sleeps).send("x")
    assert sleeps == [1, 2]


def test_client_error_is_not_retried() -> None:
    sleeps: list[float] = []
    with pytest.raises(TelegramError, match="回應 403"):
        sender(Fake(Response(403, b"not json")), sleeps).send("x")
    assert sleeps == []


@pytest.mark.parametrize("data", [b"[]", b'{"parameters": null}', b'{"parameters": []}'])
def test_unexpected_error_bodies_fail_cleanly(data: bytes) -> None:
    sleeps: list[float] = []
    with pytest.raises(TelegramError, match="回應 429"):
        sender(Fake(Response(429, data)), sleeps).send("x")
    with pytest.raises(TelegramError, match="回應 400"):
        sender(Fake(Response(400, data)), sleeps).send("x")
    assert sleeps == []


def test_messages_are_spaced_apart() -> None:
    sleeps: list[float] = []
    fake = Fake(ok(), Response(400, b"{}"), ok(), ok())
    s = sender(fake, sleeps)
    s.send("a")
    with pytest.raises(TelegramError):
        s.send("b")
    s.send("c" * 4096 + "\n" + "d")
    assert len(fake.requests) == 4
    assert sleeps == [MESSAGE_INTERVAL_SECONDS] * 3
