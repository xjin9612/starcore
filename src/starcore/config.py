"""讀取並驗證 config.toml。"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

LOCALES = ("zh-TW", "en")

# 網址會寫進 HTML 屬性與 Telegram 訊息，這些字元一律拒絕。
_UNSAFE = re.compile(r"[\s<>\"'`\\]")


def _https_host(url: str) -> str | None:
    """https:// 網址的主機名稱；其他 scheme 或無法解析（例如不合法的 IPv6）時回傳 None。"""
    try:
        parts = urlsplit(url)
        return parts.hostname if parts.scheme == "https" else None
    except ValueError:
        return None


class ConfigError(ValueError):
    """設定檔內容不合法。訊息包含出錯的鍵路徑。"""


@dataclass(frozen=True)
class Config:
    locale: str
    timezone: str
    """IANA 時區名稱，已確認存在。"""
    site_url: str
    """結尾一定是 /；空字串表示沒有設定。"""
    starstrata_url: str
    """結尾一定是 /；空字串表示不讀取 starstrata。"""
    starfault_url: str = ""
    """結尾一定是 /；空字串表示頁尾不列 starfault。"""


class _Section:
    """逐鍵讀取一個 TOML 表，結束時拒絕未讀取的鍵。"""

    def __init__(self, root: dict[str, Any], name: str) -> None:
        value = root.get(name)
        if not isinstance(value, dict):
            raise ConfigError(f"[{name}]: 缺少此區段或不是表格")
        self._data: dict[str, Any] = value
        self._name = name
        self._read: set[str] = set()

    def get_str(self, key: str, *, allow_empty: bool = False) -> str:
        self._read.add(key)
        value = self._data.get(key)
        if not isinstance(value, str) or (not value and not allow_empty):
            raise ConfigError(f"{self._name}.{key}: 必須是{'' if allow_empty else '非空'}字串")
        return value

    def get_url(self, key: str) -> str:
        """https:// 網址或空字串，回傳時補上結尾的 /。不可含 ? 與 #：呼叫端會在後面接路徑與路由。"""
        value = self.get_str(key, allow_empty=True).strip()
        if not value:
            return ""
        if not _https_host(value) or "?" in value or "#" in value or _UNSAFE.search(value):
            raise ConfigError(
                f"{self._name}.{key}: 必須是空字串或 https:// 網址，"
                "不可含空白、引號、<、>、\\、?、#"
            )
        return value if value.endswith("/") else value + "/"

    def finish(self) -> None:
        unknown = sorted(set(self._data) - self._read)
        if unknown:
            raise ConfigError(f"[{self._name}]: 未知的設定 {', '.join(unknown)}")


def parse_config(data: dict[str, Any]) -> Config:
    unknown = sorted(set(data) - {"site", "starstrata", "starfault"})
    if unknown:
        raise ConfigError(f"未知的區段 {', '.join(unknown)}")
    site = _Section(data, "site")
    locale = site.get_str("locale")
    if locale not in LOCALES:
        raise ConfigError(f"site.locale: 無效的值 {locale!r}，可用值為 {', '.join(LOCALES)}")
    timezone = site.get_str("timezone")
    try:
        ZoneInfo(timezone)
    except ZoneInfoNotFoundError, ValueError:
        raise ConfigError(f"site.timezone: 找不到時區 {timezone!r}") from None
    site_url = site.get_url("url")
    site.finish()
    starstrata = _Section(data, "starstrata")
    starstrata_url = starstrata.get_url("url")
    starstrata.finish()
    starfault = _Section(data, "starfault")
    starfault_url = starfault.get_url("url")
    starfault.finish()
    return Config(locale, timezone, site_url, starstrata_url, starfault_url)


def load_config(path: Path) -> Config:
    try:
        # Windows 的編輯器存成 UTF-8 時常在開頭加 BOM，tomllib 不接受。
        data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise ConfigError(f"無法讀取 {path}：{e}") from None
    return parse_config(data)
