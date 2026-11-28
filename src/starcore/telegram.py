"""發送 Telegram 訊息。與 starstrata 的 telegram 模組同一套規則。"""

from __future__ import annotations

import re
import time
from collections.abc import Callable

from starcore.http import Response, Transport, TransportError, post_json, urllib_transport

API_BASE = "https://api.telegram.org"

# Bot API sendMessage 的 text 上限。
MAX_MESSAGE_LENGTH = 4096

# 429 回應的 retry_after 不超過此秒數才等待重試。
MAX_RETRY_AFTER_SECONDS = 60

# 每則訊息最多嘗試次數。連線錯誤與 5xx 的重試間隔依序為 1、2 秒。
MAX_ATTEMPTS = 3

# 同一個 sender 兩則訊息之間的秒數。Telegram 對同一群組約每分鐘 20 則：
# https://core.telegram.org/bots/faq#my-bot-is-hitting-limits-how-do-i-avoid-this
MESSAGE_INTERVAL_SECONDS = 3

_THREAD_ID = re.compile(r"[0-9]+")


class TelegramError(Exception):
    """發送失敗。訊息不含 bot token。"""


def thread_id(value: str) -> int | None:
    """解析 TELEGRAM_THREAD_ID：空白回傳 None，不是正整數時丟出 ValueError。"""
    value = value.strip()
    if not value:
        return None
    if not _THREAD_ID.fullmatch(value) or int(value) < 1:
        raise ValueError(f"TELEGRAM_THREAD_ID 必須是正整數：{value!r}")
    return int(value)


def split_message(text: str, limit: int = MAX_MESSAGE_LENGTH) -> list[str]:
    """依行切成不超過 limit 字元的段落。單行超過 limit 時硬切，切點不會避開 HTML 標籤。"""
    chunks: list[str] = []
    current = ""
    for line in text.split("\n"):
        while len(line) > limit:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(line[:limit])
            line = line[limit:]
        candidate = f"{current}\n{line}" if current else line
        if len(candidate) > limit:
            chunks.append(current)
            current = line
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


class TelegramSender:
    """bot token 只出現在請求網址，不會寫進例外訊息。

    每則訊息與每個分段之前等待 MESSAGE_INTERVAL_SECONDS，第一則除外；失敗的訊息也算一則。
    """

    def __init__(
        self,
        token: str,
        chat_id: str,
        *,
        thread_id: int | None = None,
        transport: Transport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """thread_id 是群組主題（forum topic）的 ID；None 表示不指定主題。"""
        self._url = f"{API_BASE}/bot{token}/sendMessage"
        self._chat_id = chat_id
        self._thread_id = thread_id
        self._transport = transport or urllib_transport
        self._sleep = sleep
        self._started = False

    def send(self, html_text: str) -> None:
        """以 HTML parse mode 發送，超過長度上限時分段。

        sendMessage 不是冪等操作：Telegram 已收下但回應失敗時，重試會重複發送。
        """
        for chunk in split_message(html_text):
            self._send_one(chunk)

    def _send_one(self, text: str) -> None:
        if self._started:
            self._sleep(MESSAGE_INTERVAL_SECONDS)
        self._started = True
        payload: dict[str, object] = {
            "chat_id": self._chat_id,
            "text": text,
            "parse_mode": "HTML",
            "link_preview_options": {"is_disabled": True},
        }
        if self._thread_id is not None:
            payload["message_thread_id"] = self._thread_id
        request = post_json(self._url, payload)
        for attempt in range(MAX_ATTEMPTS):
            last = attempt + 1 == MAX_ATTEMPTS
            try:
                response = self._transport(request)
            except TransportError as e:
                if last:
                    raise TelegramError(f"連線失敗：{e}") from None
                self._sleep(2**attempt)
                continue
            status = response.status
            if status == 429 and not last:
                retry_after = _retry_after(response)
                if retry_after is not None and retry_after <= MAX_RETRY_AFTER_SECONDS:
                    self._sleep(retry_after)
                    continue
            if status >= 500 and not last:
                self._sleep(2**attempt)
                continue
            if status != 200:
                raise TelegramError(f"回應 {status}：{_description(response)}")
            return


def _retry_after(response: Response) -> int | None:
    try:
        value = response.json().get("parameters", {}).get("retry_after")
    except ValueError, AttributeError:
        return None
    return value if type(value) is int and value >= 0 else None


def _description(response: Response) -> str:
    try:
        return str(response.json().get("description", ""))[:200]
    except ValueError, AttributeError:
        return ""
