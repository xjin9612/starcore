"""把 tags.toml 的推薦程度、來源與 Tag 總綱寫進 skills/starcore-article/SKILL.md。

SKILL.md 裡 <!-- sync:start X --> 與 <!-- sync:end X --> 之間的內容由這支程式產生，手改會被覆蓋。

    uv run python tools/sync_skill.py          # 更新 SKILL.md
    uv run python tools/sync_skill.py --check  # 只檢查是否一致，不一致時結束碼 1（CI 用）
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from starcore.articles import TAGS_MAX, TAGS_MIN
from starcore.vocab import Vocab, VocabError, load_vocab

ROOT = Path(__file__).resolve().parent.parent
TAGS = ROOT / "tags.toml"
SKILL = ROOT / "skills" / "starcore-article" / "SKILL.md"
# 專案狀態分類的 key；它的標籤只在項目還不穩定時才加。
STATUS = "status"
# 項目類型分類的 key，用在「組合」規則。
TYPE = "type"
# 只有作者能判斷的標籤（個人喜好、親自驗證），寫文章的 agent 不能自己加。
OWNER_ONLY = ("favorites", "tested")


def cell(text: str) -> str:
    """Markdown 表格的儲存格：跳脫 |。"""
    return text.replace("|", "\\|")


def blocks(vocab: Vocab) -> dict[str, str]:
    r = ["## 推薦程度", "", "欄位 `rating` 擇一，由高到低：", "", "| 值 | 意思 |", "|---|---|"]
    r += [f"| {cell(x.label)} | {cell(x.desc)} |" for x in vocab.ratings]
    labels = "、".join(x.label for x in vocab.sources)
    s = ["## 來源", "", f"欄位 `source` 擇一：{labels}。"]
    required = "」或「".join(vocab.required_labels)
    rules = [
        f"每篇至少包含一個「{required}」標籤。",
        f"每篇 {TAGS_MIN} 到 {TAGS_MAX} 個標籤。",
    ]
    kind = next((c for c in vocab.categories if c.key == TYPE), None)
    combo = [f"「{required}」"] + ([f"「{kind.label}」"] if kind is not None else [])
    rules.append(f"組合：{' + '.join(combo)} + 其他（選填）。")
    status = next((c for c in vocab.categories if c.key == STATUS), None)
    if status is not None:
        rules.append(f"還不穩定時才加「{status.label}」標籤；穩定可用的項目不加。")
    rules.append("「Trending」與「已封存」由網站自動判斷，不要寫進 tags。")
    owner_only = [f"`{t}`" for t in OWNER_ONLY if vocab.category_of(t) is not None]
    if owner_only:
        rules.append(f"{'、'.join(owner_only)} 只在使用者明確指定時才加。")
    t = ["## Tag 總綱", "", "### 規則（必須遵守）", ""]
    t += [f"{i}. {rule}" for i, rule in enumerate(rules, start=1)]
    for c in vocab.categories:
        title = f"### {c.label}" + ("（至少選一個）" if c.required else "")
        t += ["", title, "", "| 標籤 | 說明 |", "|---|---|"]
        t += [f"| `{x.tag}` | {cell(x.desc)} |" for x in c.tags]
    return {"ratings": "\n".join(r), "sources": "\n".join(s), "tags": "\n".join(t)}


def render(text: str, vocab: Vocab) -> str:
    for name, body in blocks(vocab).items():
        pat = re.compile(rf"(<!-- sync:start {name} -->\n)(.*?)(<!-- sync:end {name} -->)", re.S)
        m = pat.search(text)
        if not m:
            raise SystemExit(f"SKILL.md 缺少 sync:start/end {name} 標記")
        text = text[: m.start(2)] + body + "\n" + text[m.end(2) :]
    return text


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="從 tags.toml 更新 SKILL.md 的同步區塊")
    parser.add_argument("--check", action="store_true", help="只檢查是否一致，不寫檔")
    args = parser.parse_args(argv)
    try:
        vocab = load_vocab(TAGS)
    except VocabError as e:
        print(e, file=sys.stderr)
        return 2
    try:
        old = SKILL.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        print(f"無法讀取 {SKILL}：{e}", file=sys.stderr)
        return 2
    new = render(old, vocab)
    if args.check:
        if new != old:
            print(
                "SKILL.md 與 tags.toml 不一致，請執行 uv run python tools/sync_skill.py",
                file=sys.stderr,
            )
            return 1
        return 0
    try:
        SKILL.write_text(new, encoding="utf-8")
    except OSError as e:
        print(f"無法寫入 {SKILL}：{e}", file=sys.stderr)
        return 2
    print("已更新" if new != old else "已是最新", SKILL.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
