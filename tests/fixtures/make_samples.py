"""產生測試用的 10 篇示意文章（articles/<owner>/<name>.md）。

文章格式照 starcore-article skill。內容依 starstrata 收錄的 repo 說明撰寫，評分與評語只為呈現版面，
不是真實評測；每篇開頭都有「示意文章」的引言。`example-org/legacy-sync` 是虛構的 repo。

    python tests/fixtures/make_samples.py tests/fixtures/articles
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

type Pairs = list[tuple[str, str]]

NOTE = "> （示意文章）這篇是原型用的範例，依 starstrata 收錄的 repo 說明撰寫，評分與評語只為呈現版面，不是真實評測。"


def fm(**kw: str | list[str] | None) -> str:
    lines = ["---"]
    for k, v in kw.items():
        if v is None:
            continue
        if isinstance(v, list):
            v = "[" + ", ".join(v) + "]"
        lines.append(f"{k}: {v}")
    return "\n".join([*lines, "---", ""])


def scores(rows: list[tuple[int, str]]) -> str:
    t = ["| 面向 | 分數 | 理由 |", "|---|:---:|---|"]
    names = ["功能完整度", "易用性", "文檔品質", "社群活躍度", "長期前景"]
    for n, (s, why) in zip(names, rows, strict=True):
        t.append(f"| {n} | {'★' * s}{'☆' * (5 - s)} {s}/5 | {why} |")
    return "\n".join(t)


def article(
    meta: dict[str, Any],
    title: str,
    intro: str,
    features: Pairs,
    scenes: Pairs,
    pros: list[str],
    cons: list[str],
    alts: list[str],
    support: Pairs,
    score_rows: list[tuple[int, str]],
    rating_why: str,
    audience: str,
    refs: Pairs,
) -> str:
    body = [
        f"# {title}",
        "",
        NOTE,
        "",
        "## 📌 項目簡介",
        "",
        intro,
        "",
        "## ✨ 主要功能",
        "",
        *[f"- **{k}**：{v}" for k, v in features],
        "",
        "## 🎯 使用場景",
        "",
        *[f"- **{k}**：{v}" for k, v in scenes],
        "",
        "## ⚖️ 優劣分析",
        "",
        "**優點**",
        "",
        *[f"- {x}" for x in pros],
        "",
        "**限制**",
        "",
        *[f"- {x}" for x in cons],
        "",
    ]
    if alts:
        body += ["**替代方案**", "", *[f"- {x}" for x in alts], ""]
    body += [
        "## 🛠️ 項目支援",
        "",
        *[f"- **{k}**：{v}" for k, v in support],
        "",
        "## 📊 評估總結",
        "",
        scores(score_rows),
        "",
        f"**推薦指數**：{meta['rating']}。{rating_why}",
        "",
        f"**適合對象**：{audience}",
        "",
        "## 🔗 參考來源",
        "",
        *[f"- [{t}]({u})" for t, u in refs],
        "",
    ]
    return fm(**meta) + "\n".join(body)


A: list[tuple[str, str]] = []

A.append(
    (
        "obra/superpowers",
        article(
            dict(
                title="superpowers",
                summary="讓 coding agent 照固定方法論開發的 skill 框架",
                discovered="2026-11-24",
                repo="obra/superpowers",
                tags=["multi-lang", "dev-tools", "ai", "stable", "favorites"],
                rating="必備",
                source="starstrata",
                source_url="https://xjin9612.github.io/starstrata/#/repo/obra/superpowers",
            ),
            "superpowers",
            "一套給 coding agent 用的 skills 框架與軟體開發方法論。它把「先釐清需求、再規劃、寫測試、最後驗證」這類流程寫成 agent 會自動套用的 skill，目標是讓 agent 做事有紀律，而不是想到哪寫到哪。",
            [
                ("核心特色", "以 skill 的形式定義開發流程，agent 在對應情境自動載入。"),
                ("技術亮點", "內容是純文字的流程說明，不需要額外執行環境。"),
                ("使用方式", "依 README 安裝到支援 skills 的 agent 工具後，正常下指令即可。"),
            ],
            [
                ("適用情況", "用 agent 做多步驟、需要規劃的開發任務。"),
                ("目標用戶", "已經重度使用 coding agent、想讓輸出更穩定的開發者。"),
                ("實際應用", "新功能開發前先讓 agent 走需求釐清與設計流程。"),
            ],
            ["流程完整，涵蓋從需求到驗證。", "純文字 skill，安裝前容易逐檔審閱。"],
            ["流程偏重，小任務可能顯得繁瑣。", "效果依賴 agent 是否確實遵循 skill。"],
            ["自己用 skill-creator 寫貼合工作流的 skill。"],
            [
                ("安裝方式", "依 README 的指示安裝。"),
                ("文檔品質", "README 說明清楚。"),
                ("社群活躍度", "star 數高，近期仍持續更新。"),
                ("授權條款", "請以 repo 的 LICENSE 為準（示意文章未查證）。"),
            ],
            [
                (5, "流程涵蓋完整"),
                (4, "安裝簡單，但要熟悉流程"),
                (4, "README 清楚"),
                (5, "社群關注度高"),
                (4, "agent 工具快速演進，需持續跟上"),
            ],
            "方法論本身比工具更有價值，即使不直接安裝，也值得參考它的流程設計。",
            "重度使用 coding agent 的開發者。",
            [("GitHub", "https://github.com/obra/superpowers")],
        ),
    )
)

A.append(
    (
        "firecrawl/firecrawl",
        article(
            dict(
                title="Firecrawl",
                summary="一個 API 搜尋、爬取並轉成 LLM 可用格式的網頁資料服務",
                discovered="2026-11-24",
                repo="firecrawl/firecrawl",
                homepage="https://www.firecrawl.dev",
                tags=["typescript", "api", "ai", "self-hosted", "stable"],
                rating="推薦",
                source="社群",
                source_url="https://example.com/post/firecrawl",
            ),
            "Firecrawl",
            "給 agent 用的網頁資料基礎設施：用同一個 API 搜尋、爬取網頁並存取多種資料來源，輸出 LLM 好處理的格式（例如 Markdown）。省去自己寫爬蟲、處理動態頁面與清理 HTML 的工作。",
            [
                ("核心特色", "搜尋、單頁擷取、整站爬取整合在一組 API。"),
                ("技術亮點", "輸出乾淨的 Markdown，適合直接餵給模型。"),
                ("使用方式", "使用雲端服務的 API key，或依文件自架。"),
            ],
            [
                ("適用情況", "RAG、agent 需要讀取外部網頁內容時。"),
                ("目標用戶", "打造 agent 或知識庫的開發者。"),
                ("實際應用", "把產品文件整站爬成 Markdown 建索引。"),
            ],
            ["省下大量爬蟲與清理工作。", "可自架，資料不必經過第三方。"],
            ["雲端服務依用量計費。", "自架需要自行維運相關服務。"],
            ["自己用 Playwright 加 HTML 轉 Markdown 工具組合。"],
            [
                ("安裝方式", "雲端 API，或依文件自架。"),
                ("文檔品質", "官方文件完整。"),
                ("社群活躍度", "star 數高、更新頻繁。"),
                ("授權條款", "請以 repo 的 LICENSE 為準；自架與商用前先確認條款。"),
            ],
            [
                (5, "API 涵蓋常見需求"),
                (4, "上手快"),
                (4, "文件完整"),
                (5, "非常活躍"),
                (4, "需求明確"),
            ],
            "解決的是每個 agent 專案都會遇到的問題，值得優先評估。",
            "做 agent、RAG 的開發者。",
            [
                ("GitHub", "https://github.com/firecrawl/firecrawl"),
                ("官方網站", "https://www.firecrawl.dev"),
            ],
        ),
    )
)

A.append(
    (
        "nginx/nginx",
        article(
            dict(
                title="NGINX",
                summary="高效能的 web server、反向代理與負載平衡器",
                discovered="2026-11-20",
                repo="nginx/nginx",
                homepage="https://nginx.org",
                tags=["cpp", "backend", "devops", "stable", "production"],
                rating="必備",
                source="其他",
            ),
            "NGINX",
            "NGINX 官方的開源 repository。作為 web server、反向代理、負載平衡與快取，是後端與運維最常見的基礎元件之一。",
            [
                ("核心特色", "反向代理、負載平衡、靜態檔服務、快取。"),
                ("技術亮點", "事件驅動架構，資源占用低。"),
                ("使用方式", "透過設定檔描述 server 與路由規則。"),
            ],
            [
                ("適用情況", "需要把多個服務放在同一個入口、或服務靜態檔時。"),
                ("目標用戶", "後端與運維。"),
                ("實際應用", "作為應用前面的反向代理並處理 TLS。"),
            ],
            ["成熟穩定，資料與範例多。", "效能好、資源占用低。"],
            ["設定檔語法需要時間熟悉。", "部分進階功能屬於商業版。"],
            ["Caddy（設定較簡單、自動 TLS）", "Traefik（適合容器環境）"],
            [
                ("安裝方式", "各平台套件管理器都有。"),
                ("文檔品質", "官方文件完整。"),
                ("社群活躍度", "長期維護。"),
                ("授權條款", "2-clause BSD。"),
            ],
            [
                (5, "功能完整"),
                (3, "設定需要學習"),
                (5, "文件與範例多"),
                (5, "長期維護"),
                (5, "基礎元件"),
            ],
            "幾乎每個後端專案都會碰到，熟悉它的投資報酬率很高。",
            "後端、運維、全端開發者。",
            [("GitHub", "https://github.com/nginx/nginx"), ("官方網站", "https://nginx.org")],
        ),
    )
)


def short(
    repo: str,
    title: str,
    summary: str,
    discovered: str,
    tags: list[str],
    rating: str,
    source: str,
    desc: str,
    why: str,
    homepage: str | None = None,
    source_url: str | None = None,
    audience: str = "對這個領域有興趣的開發者。",
) -> tuple[str, str]:
    return (
        repo,
        article(
            dict(
                title=title,
                summary=summary,
                discovered=discovered,
                repo=repo,
                homepage=homepage,
                tags=tags,
                rating=rating,
                source=source,
                source_url=source_url,
            ),
            title,
            desc,
            [
                ("核心特色", summary + "。"),
                ("技術亮點", "見 README 的說明。"),
                ("使用方式", "依 README 安裝。"),
            ],
            [
                ("適用情況", "需要類似功能時。"),
                ("目標用戶", audience.rstrip("。")),
                ("實際應用", "參考 README 的範例。"),
            ],
            ["定位明確。"],
            ["示意文章未實測，限制待補。"],
            [],
            [
                ("安裝方式", "依 README。"),
                ("文檔品質", "待評估。"),
                ("社群活躍度", "近期有更新。"),
                ("授權條款", "請以 repo 的 LICENSE 為準。"),
            ],
            [(4, "示意"), (3, "示意"), (3, "示意"), (4, "示意"), (3, "示意")],
            why,
            audience,
            [("GitHub", f"https://github.com/{repo}")],
        ),
    )


A.append(
    short(
        "toeverything/AFFiNE",
        "AFFiNE",
        "整合文件、白板與資料庫的開源知識庫，可自架",
        "2026-11-18",
        ["typescript", "fullstack", "self-hosted", "stable"],
        "推薦",
        "社群",
        "想取代 Notion 與 Miro 的開源知識庫，把文件、白板與資料庫放在同一個工作區，強調隱私與本機優先。",
        "需要可自架的知識庫時，是少數功能完整的選擇。",
        homepage="https://affine.pro",
        source_url="https://example.com/post/affine",
    )
)
A.append(
    short(
        "jingyaogong/minimind",
        "MiniMind：兩小時從零訓練 64M 的小型語言模型",
        "從零訓練小型語言模型的教學專案",
        "2026-11-12",
        ["python", "ai", "learning", "experimental"],
        "可參考",
        "starstrata",
        "用很小的模型和低成本示範語言模型的完整訓練流程，適合想理解 LLM 原理的人動手做一次。",
        "當作學習教材很好，但不是拿來用在產品的模型。",
        source_url="https://xjin9612.github.io/starstrata/#/repo/jingyaogong/minimind",
    )
)
A.append(
    short(
        "mvanhorn/last30days-skill",
        "last30days-skill",
        "跨多個社群平台研究主題並整理摘要的 agent skill",
        "2026-11-10",
        ["python", "ai", "automation", "beta"],
        "可參考",
        "starstrata",
        "讓 agent 針對一個主題，到多個社群平台與網路搜尋近期內容，整理成有依據的摘要。",
        "概念實用，但依賴多個外部平台，穩定性要實測。",
    )
)
A.append(
    short(
        "cathrynlavery/diagram-design",
        "diagram-design",
        "讓 coding agent 產生編輯風格圖表的 skill",
        "2026-11-05",
        ["multi-lang", "design", "ai", "stable"],
        "推薦",
        "社群",
        "一組給 coding agent 的圖表設計 skill，提供多種圖表樣式，只用 HTML 與 SVG 完成。",
        "想讓 agent 產出的圖表更好看時，值得裝來試。",
        source_url="https://example.com/post/diagram-design",
    )
)
A.append(
    short(
        "HKUDS/CLI-Anything",
        "CLI-Anything",
        "把一般軟體包成 agent 可操作的命令列介面",
        "2026-10-28",
        ["python", "cli-tools", "ai", "experimental"],
        "觀望",
        "社群",
        "目標是讓各種軟體都能被 agent 操作：替軟體產生命令列介面，agent 透過 CLI 控制。",
        "方向有意思，但成熟度與實際效果還需要觀察。",
    )
)
A.append(
    short(
        "Tracer-Cloud/opensre",
        "OpenSRE",
        "協助排查 CI/CD 與線上問題的開源 agent",
        "2026-10-20",
        ["python", "devops", "ai", "beta", "self-hosted"],
        "觀望",
        "starstrata",
        "提升 CI/CD 可靠性的開源 agent，串接監控與告警資料，協助找出問題根因。",
        "想法實用，但牽涉正式環境權限，導入前要仔細評估。",
        audience="運維與 SRE。",
    )
)
A.append(
    short(
        "example-org/legacy-sync",
        "legacy-sync（示意：已封存）",
        "同步本機與雲端資料夾的命令列工具",
        "2025-06-02",
        ["golang", "cli-tools", "stable"],
        "推薦",
        "其他",
        "這是虛構的 repo，用來呈現「收藏的項目後來被封存」時，文章頁與列表的提醒。",
        "撰寫當時是同類中好用的工具。",
    )
)


def write_samples(out: Path) -> int:
    for repo, md in A:
        p = out / (repo + ".md")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md, encoding="utf-8", newline="\n")
    return len(A)


if __name__ == "__main__":
    print(write_samples(Path(sys.argv[1])), "articles")
