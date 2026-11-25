"""讀取 starstrata 已發布的 search-index.json 與 trending.json。

只用兩個欄位：search-index.json 每列的 full_name，trending.json 每筆的 full_name。
讀不到或格式不符時記警告並視為空集合，不讓建置失敗。
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from starcore.http import Request, Transport, TransportError, send, urllib_transport

INDEX = "data/search-index.json"
TRENDING = "data/trending.json"

log = logging.getLogger(__name__)


class FormatError(ValueError):
    pass


@dataclass(frozen=True)
class Starstrata:
    tracked: frozenset[str]
    """starstrata 有追蹤的 repo，小寫的 owner/name。"""
    trending: frozenset[str]
    """今天在任一 Trending 榜（任何期間、任何語言）上的 repo，小寫的 owner/name。"""


def parse_index(data: Any) -> frozenset[str]:
    """search-index.json：[[full_name, language, stars], ...]。"""
    if not isinstance(data, list):
        raise FormatError("search-index.json 不是陣列")
    names = set()
    for row in data:
        if not isinstance(row, list) or not row or not isinstance(row[0], str):
            raise FormatError("search-index.json 的列不是 [full_name, ...]")
        names.add(row[0].lower())
    return frozenset(names)


def parse_trending(data: Any) -> frozenset[str]:
    """trending.json：{period: {all | <語言>: [{full_name, ...}]}}。"""
    if not isinstance(data, dict):
        raise FormatError("trending.json 不是物件")
    names = set()
    for boards in data.values():
        if not isinstance(boards, dict):
            raise FormatError("trending.json 的期間不是物件")
        for items in boards.values():
            if not isinstance(items, list):
                raise FormatError("trending.json 的榜單不是陣列")
            for item in items:
                if not isinstance(item, dict) or not isinstance(item.get("full_name"), str):
                    raise FormatError("trending.json 的項目沒有 full_name")
                names.add(item["full_name"].lower())
    return frozenset(names)


def _read(
    name: str,
    file: Path | None,
    base_url: str,
    transport: Transport,
    sleep: Callable[[float], None],
) -> Any:
    """file 優先於 base_url。讀不到時丟出 OSError、ValueError 或 TransportError。"""
    if file is not None:
        return json.loads(file.read_text(encoding="utf-8"))
    response = send(transport, Request("GET", base_url + name), sleep=sleep)
    if response.status != 200:
        raise OSError(f"HTTP {response.status}")
    return response.json()


def load(
    base_url: str,
    *,
    index_file: Path | None = None,
    trending_file: Path | None = None,
    transport: Transport | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> Starstrata:
    """base_url 是 starstrata 網站網址（結尾 /）；空字串且沒有指定檔案時不讀取。

    transport 預設為 urllib_transport。
    """
    transport = transport or urllib_transport
    result: list[frozenset[str]] = []
    for name, file, parse in (
        (INDEX, index_file, parse_index),
        (TRENDING, trending_file, parse_trending),
    ):
        if file is None and not base_url:
            result.append(frozenset())
            continue
        source = str(file) if file is not None else base_url + name
        try:
            result.append(parse(_read(name, file, base_url, transport, sleep)))
        except (OSError, ValueError, TransportError) as e:
            log.warning("讀不到 starstrata 的 %s，相關標示一律為 false：%s", source, e)
            result.append(frozenset())
    return Starstrata(tracked=result[0], trending=result[1])
