"""測試用的 config.toml。網址是測試專用的，不跟著 repo 的 config.toml 變動。"""

from __future__ import annotations

from pathlib import Path

# 內容固定的詞彙清單，不跟著 repo 的 tags.toml 變動。
TAGS = Path(__file__).parent / "fixtures" / "tags.toml"
SITE_URL = "https://me.example/starcore/"
STARSTRATA_URL = "https://starstrata.example/"
STARFAULT_URL = "https://starfault.example/"


def write_config(
    path: Path,
    *,
    locale: str = "zh-TW",
    site_url: str = SITE_URL,
    starstrata_url: str = STARSTRATA_URL,
    starfault_url: str = STARFAULT_URL,
) -> None:
    path.write_text(
        f'[site]\nlocale = "{locale}"\ntimezone = "Asia/Taipei"\nurl = "{site_url}"\n\n'
        f'[starstrata]\nurl = "{starstrata_url}"\n\n[starfault]\nurl = "{starfault_url}"\n',
        encoding="utf-8",
    )
