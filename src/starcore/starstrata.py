"""讀取 starstrata 已發布的 search-index.json、trending.json 與 meta.json。

只用三個欄位：search-index.json 每列與 trending.json 每筆的 full_name、meta.json 的 data_date。
讀不到或格式不符時記警告並當作沒有資料，不讓建置失敗。
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from starcore.http import Request, Transport, TransportError, send, urllib_transport

INDEX = "data/search-index.json"
TRENDING = "data/trending.json"
META = "data/meta.json"

type Boards = Mapping[str, tuple[tuple[str, str], ...]]
"""小寫的 owner/name → 所在的 Trending 榜：(期間, 語言)，用 starstrata 的代號。"""

log = logging.getLogger(__name__)


class FormatError(ValueError):
    pass


@dataclass(frozen=True)
class Starstrata:
    tracked: Mapping[str, str]
    """starstrata 有追蹤的 repo：小寫的 owner/name → starstrata 用的名稱。"""
    trending: Boards
    trending_date: str | None
    """trending 的資料日期；讀不到時為 None。"""


def parse_index(data: Any) -> dict[str, str]:
    """search-index.json：[[full_name, language, stars], ...]。"""
    if not isinstance(data, list):
        raise FormatError("search-index.json 不是陣列")
    names = {}
    for row in data:
        if not isinstance(row, list) or not row or not isinstance(row[0], str):
            raise FormatError("search-index.json 的列不是 [full_name, ...]")
        names[row[0].lower()] = row[0]
    return names


def parse_trending(data: Any) -> Boards:
    """trending.json：{period: {all | <語言>: [{full_name, ...}]}}。"""
    if not isinstance(data, dict):
        raise FormatError("trending.json 不是物件")
    found: dict[str, list[tuple[str, str]]] = {}
    for period, boards in data.items():
        if not isinstance(boards, dict):
            raise FormatError("trending.json 的期間不是物件")
        for language, items in boards.items():
            if not isinstance(items, list):
                raise FormatError("trending.json 的榜單不是陣列")
            for item in items:
                if not isinstance(item, dict) or not isinstance(item.get("full_name"), str):
                    raise FormatError("trending.json 的項目沒有 full_name")
                found.setdefault(item["full_name"].lower(), []).append((period, language))
    return {name: tuple(boards) for name, boards in found.items()}


def parse_data_date(data: Any) -> str:
    """meta.json 的 data_date，YYYY-MM-DD。"""
    value = data.get("data_date") if isinstance(data, dict) else None
    if not isinstance(value, str):
        raise FormatError("meta.json 沒有 data_date")
    return date.fromisoformat(value).isoformat()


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
    """base_url 是 starstrata 網站網址（結尾 /）；空字串且沒有指定檔案時不讀取。"""
    transport = transport or urllib_transport

    def read[T](name: str, file: Path | None, parse: Callable[[Any], T], default: T) -> T:
        if file is None and not base_url:
            return default
        source = str(file) if file is not None else base_url + name
        try:
            return parse(_read(name, file, base_url, transport, sleep))
        except (OSError, ValueError, TransportError) as e:
            log.warning("讀不到 starstrata 的 %s，略過對應的標示：%s", source, e)
            return default

    # 網站上的資料日期不適用於本機的 trending.json。
    local = trending_file is not None
    return Starstrata(
        tracked=read(INDEX, index_file, parse_index, {}),
        trending=read(TRENDING, trending_file, parse_trending, {}),
        trending_date=None if local else read(META, None, parse_data_date, None),
    )
