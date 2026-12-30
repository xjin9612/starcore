"""config.py 的測試。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from starcore.config import Config, ConfigError, load_config, parse_config

ROOT = Path(__file__).resolve().parent.parent
URL_ERROR = "site.url: 必須是空字串或 https:// 網址"


def raw(**site: Any) -> dict[str, Any]:
    base = {"locale": "zh-TW", "timezone": "Asia/Taipei", "url": "https://me.example/starcore"}
    return {"site": base | site, "starstrata": {"url": ""}, "starfault": {"url": ""}}


def test_repo_config_is_valid() -> None:
    """repo 的設定值可以自由修改，測試只確認讀得進來。"""
    load_config(ROOT / "config.toml")


def test_urls_get_trailing_slash_and_may_be_empty() -> None:
    assert parse_config(raw()) == Config("zh-TW", "Asia/Taipei", "https://me.example/starcore/", "")
    assert parse_config(raw(url=" ")).site_url == ""


@pytest.mark.parametrize(
    ("data", "message"),
    [
        (raw(locale="ja"), "site.locale: 無效的值 'ja'"),
        (raw(timezone="Mars/Base"), "site.timezone: 找不到時區"),
        (raw(timezone=""), "site.timezone: 必須是非空字串"),
        (raw(timezone="../x"), "site.timezone: 找不到時區"),
        (raw(url="http://me.example/"), URL_ERROR),
        (raw(url="https://"), URL_ERROR),
        (raw(url="https://me.example/a b"), URL_ERROR),
        (raw(url='https://me.example/"x'), URL_ERROR),
        *[(raw(url=f"https://me.example/{c}x"), URL_ERROR) for c in "<>'`\\"],
        (raw(url="https://[x"), URL_ERROR),
        (raw(url="https://[zz]/"), URL_ERROR),
        (raw(url="https://me.example/?a=1"), URL_ERROR),
        (raw(url="https://me.example/#/"), URL_ERROR),
        (raw(url=1), "site.url: 必須是字串"),
        (raw(extra=1), "[site]: 未知的設定 extra"),
        (raw() | {"notify": {}}, "未知的區段 notify"),
        ({"site": raw()["site"]}, "[starstrata]: 缺少此區段"),
        (
            raw() | {"starstrata": {"url": "ftp://x"}},
            "starstrata.url: 必須是空字串或 https:// 網址",
        ),
        (raw() | {"starstrata": {"url": "", "x": 1}}, "[starstrata]: 未知的設定 x"),
        ({k: v for k, v in raw().items() if k != "starfault"}, "[starfault]: 缺少此區段"),
        (raw() | {"starfault": {"url": "http://x"}}, "starfault.url: 必須是空字串或 https:// 網址"),
    ],
)
def test_invalid_config(data: dict[str, Any], message: str) -> None:
    with pytest.raises(ConfigError) as e:
        parse_config(data)
    assert message in str(e.value)


def test_config_with_a_bom_is_accepted(tmp_path: Path) -> None:
    """Windows 的編輯器存成 UTF-8 時常在開頭加 BOM。"""
    plain, bom = tmp_path / "plain.toml", tmp_path / "bom.toml"
    plain.write_bytes((ROOT / "config.toml").read_bytes())
    bom.write_bytes(b"\xef\xbb\xbf" + plain.read_bytes())
    assert load_config(bom) == load_config(plain)


@pytest.mark.parametrize(
    "content",
    [b"site = [", "# 註解\n".encode("big5") + b"[site]\n", None],
    ids=["toml", "big5", "missing"],
)
def test_unreadable_config(tmp_path: Path, content: bytes | None) -> None:
    path = tmp_path / "c.toml"
    if content is not None:
        path.write_bytes(content)
    with pytest.raises(ConfigError, match="無法讀取"):
        load_config(path)
