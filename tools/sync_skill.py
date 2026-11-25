"""把 tags.toml 的推薦程度、來源與 Tag 總綱寫進 skills/starcore-article/SKILL.md。

SKILL.md 裡 <!-- sync:start X --> 與 <!-- sync:end X --> 之間的內容由這支程式產生，手改會被覆蓋。

    python tools/sync_skill.py          # 更新 SKILL.md
    python tools/sync_skill.py --check  # 只檢查是否一致，不一致時結束碼 1（CI 用）
"""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TAGS = ROOT / "tags.toml"
SKILL = ROOT / "skills" / "starcore-article" / "SKILL.md"


def blocks(vocab: dict[str, Any]) -> dict[str, str]:
    r = ["## 推薦程度", "", "欄位 `rating` 四選一，由高到低：", "", "| 值 | 意思 |", "|---|---|"]
    r += [f"| {x['label']} | {x['desc']} |" for x in vocab["ratings"]]
    labels = "、".join(x["label"] for x in vocab["sources"])
    s = ["## 來源", "", f"欄位 `source` 擇一：{labels}。"]
    req = [c["label"] for c in vocab["category"] if c.get("required")]
    t = [
        "## Tag 總綱",
        "",
        "### 規則（必須遵守）",
        "",
        f"1. 每篇必須包含一個「{'」或「'.join(req)}」標籤。",
        "2. 每篇 3 到 5 個標籤。",
        "3. 組合：技術類別 + 項目類型 + 狀態 + 其他（選填）。",
        "4. 「熱門」與「已封存」由網站自動判斷，不要寫進 tags。",
    ]
    for c in vocab["category"]:
        title = f"### {c['label']}" + ("（必選一個）" if c.get("required") else "")
        t += ["", title, "", "| 標籤 | 說明 |", "|---|---|"]
        t += [f"| `{x['tag']}` | {x['desc']} |" for x in c["tags"]]
    return {"ratings": "\n".join(r), "sources": "\n".join(s), "tags": "\n".join(t)}


def render(text: str, vocab: dict[str, Any]) -> str:
    for name, body in blocks(vocab).items():
        pat = re.compile(rf"(<!-- sync:start {name} -->\n)(.*?)(<!-- sync:end {name} -->)", re.S)
        m = pat.search(text)
        if not m:
            raise SystemExit(f"SKILL.md 缺少 sync:start/end {name} 標記")
        text = text[: m.start(2)] + body + "\n" + text[m.end(2) :]
    return text


def main(argv: list[str]) -> int:
    vocab = tomllib.loads(TAGS.read_text(encoding="utf-8"))
    old = SKILL.read_text(encoding="utf-8")
    new = render(old, vocab)
    if "--check" in argv:
        if new != old:
            print(
                "SKILL.md 與 tags.toml 不一致，請執行 python tools/sync_skill.py", file=sys.stderr
            )
            return 1
        return 0
    SKILL.write_text(new, encoding="utf-8")
    print("已更新" if new != old else "已是最新", SKILL.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
