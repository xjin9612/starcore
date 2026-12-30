"""用 GitHub GraphQL 抓取文章的 repo 資訊。格式見 docs/DEVELOPMENT.md「repo 資訊」。"""

from __future__ import annotations

import json
import logging
import re
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from starcore.http import Transport, TransportError, post_json, send, urllib_transport

GRAPHQL_URL = "https://api.github.com/graphql"
BATCH_SIZE = 50
# GitHub 對查不到、轉私人或沒有權限的 repo 回報的錯誤類型。
NOT_FOUND = "NOT_FOUND"
# GitHub 偵測不到授權的 SPDX 代碼，視為沒有授權資訊。
NO_ASSERTION = "NOASSERTION"

_FIELDS = " ".join(
    [
        "nameWithOwner stargazerCount isArchived pushedAt",
        "primaryLanguage { name } licenseInfo { spdxId }",
    ]
)

log = logging.getLogger(__name__)

type Meta = dict[str, Any]

_REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_FOUND_KEYS = {"stars", "language", "license", "pushed_at", "archived", "fetched_at"}
_MISSING_KEYS = {"missing", "fetched_at"}


@dataclass
class FetchResult:
    entries: dict[str, Meta] = field(default_factory=dict)
    """查到或確定查不到（missing）的 repo；查詢失敗的 repo 不在這裡。"""
    failed: list[str] = field(default_factory=list)
    """查詢失敗的 repo，例如連線錯誤、額度用盡或 NOT_FOUND 以外的錯誤。"""
    renamed: dict[str, str] = field(default_factory=dict)
    """文章的 repo → GitHub 回傳的 nameWithOwner，兩者不同時記錄。"""


class GraphQLError(Exception):
    pass


def _query(repos: Sequence[str]) -> tuple[str, dict[str, str]]:
    params: list[str] = []
    parts: list[str] = []
    variables: dict[str, str] = {}
    for i, repo in enumerate(repos):
        owner, name = repo.split("/")
        params.append(f"$o{i}: String!, $n{i}: String!")
        parts.append(f"r{i}: repository(owner: $o{i}, name: $n{i}) {{ {_FIELDS} }}")
        variables |= {f"o{i}": owner, f"n{i}": name}
    return f"query({', '.join(params)}) {{ {' '.join(parts)} }}", variables


def _name(value: Any, key: str) -> str | None:
    """{key: 字串} 或 null 取出字串；其他形狀丟出 ValueError。"""
    if value is None:
        return None
    if not isinstance(value, dict) or key not in value:
        raise ValueError(f"{key} 格式不對")
    name = value[key]
    if not isinstance(name, str | None):
        raise ValueError(f"{key} 格式不對")
    return name


def _meta(node: Mapping[str, Any], fetched_at: str, tz: ZoneInfo) -> Meta:
    """GraphQL 的 repository 節點轉成 repo_meta.json 的條目。欄位型別不對時丟出 ValueError。"""
    stars, archived, pushed = (
        node.get("stargazerCount"),
        node.get("isArchived"),
        node["pushedAt"],
    )
    if type(stars) is not int or stars < 0 or not isinstance(archived, bool):
        raise ValueError("stargazerCount 或 isArchived 格式不對")
    if not isinstance(node.get("nameWithOwner"), str) or not isinstance(pushed, str | None):
        raise ValueError("nameWithOwner 或 pushedAt 格式不對")
    license_id = _name(node["licenseInfo"], "spdxId")
    return {
        "stars": stars,
        "language": _name(node["primaryLanguage"], "name"),
        "license": None if license_id in (None, NO_ASSERTION) else license_id,
        "pushed_at": (
            datetime.fromisoformat(pushed).astimezone(tz).date().isoformat()
            if pushed is not None
            else None
        ),
        "archived": archived,
        "fetched_at": fetched_at,
    }


class GitHubClient:
    """token 只放在 Authorization header，不寫進例外訊息或 log。"""

    def __init__(
        self,
        token: str,
        *,
        transport: Transport = urllib_transport,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._headers = {"Authorization": f"Bearer {token}", "User-Agent": "starcore"}
        self._transport = transport
        self._sleep = sleep

    def graphql(self, query: str, variables: Mapping[str, Any]) -> dict[str, Any]:
        """回傳回應的 JSON：data 是物件，errors 不存在或是物件陣列。

        HTTP 不是 200、不是 JSON 或不符合上述形狀時丟出 GraphQLError。
        """
        request = post_json(GRAPHQL_URL, {"query": query, "variables": variables}, self._headers)
        try:
            response = send(self._transport, request, sleep=self._sleep)
        except TransportError as e:
            raise GraphQLError(f"連線失敗：{e}") from None
        if response.status != 200:
            raise GraphQLError(f"HTTP {response.status}")
        try:
            body = response.json()
        except ValueError:
            raise GraphQLError("回應不是 JSON") from None
        if not isinstance(body, dict):
            raise GraphQLError("回應不是 JSON 物件")
        errors = body.get("errors")
        if errors is not None and not (
            isinstance(errors, list) and all(isinstance(e, dict) for e in errors)
        ):
            raise GraphQLError("回應的 errors 格式不對")
        if not isinstance(body.get("data"), dict):
            messages = [str(e.get("message")) for e in errors or []]
            raise GraphQLError("沒有 data：" + "；".join(messages)[:200])
        return body


def fetch(client: GitHubClient, repos: Sequence[str], fetched_at: str, tz: ZoneInfo) -> FetchResult:
    """repos 是 owner/name。每批獨立處理，一批失敗時其餘照常查詢。"""
    result = FetchResult()
    for start in range(0, len(repos), BATCH_SIZE):
        batch = list(repos[start : start + BATCH_SIZE])
        try:
            body = client.graphql(*_query(batch))
        except GraphQLError as e:
            log.warning("查詢 %d 個 repo 失敗：%s", len(batch), e)
            result.failed += batch
            continue
        missing: set[str] = set()
        errors: dict[str, str] = {}
        for error in body.get("errors") or []:
            path = error.get("path")
            if isinstance(path, list) and path and isinstance(path[0], str):
                # 只有整個 repository 查不到才能取代舊資料，子欄位錯誤一律保留舊資料。
                if len(path) == 1 and error.get("type") == NOT_FOUND:
                    missing.add(path[0])
                else:
                    errors.setdefault(path[0], str(error.get("type") or error.get("message")))
        for i, repo in enumerate(batch):
            alias = f"r{i}"
            node = body["data"].get(alias)
            if alias in errors:
                log.warning("%s：查詢失敗（%s）", repo, errors[alias])
                result.failed.append(repo)
            elif isinstance(node, dict):
                try:
                    result.entries[repo] = _meta(node, fetched_at, tz)
                except KeyError, TypeError, ValueError:
                    log.warning("%s：回應格式不對", repo)
                    result.failed.append(repo)
                    continue
                if node.get("nameWithOwner") != repo:
                    result.renamed[repo] = str(node.get("nameWithOwner"))
            elif alias in missing:
                result.entries[repo] = {"missing": True, "fetched_at": fetched_at}
            else:
                log.warning("%s：查詢失敗（沒有資料）", repo)
                result.failed.append(repo)
    return result


def _entry_error(repo: Any, entry: Any) -> str | None:
    if not isinstance(repo, str) or not _REPO.fullmatch(repo):
        return "鍵必須是 owner/name"
    if not isinstance(entry, dict):
        return "必須是物件"
    fetched_at = entry.get("fetched_at")
    try:
        if not isinstance(fetched_at, str) or datetime.fromisoformat(fetched_at).tzinfo is None:
            raise ValueError
    except ValueError:
        return "fetched_at 必須是含時區的 ISO 8601 時間"
    if "missing" in entry:
        return (
            None if set(entry) == _MISSING_KEYS and entry["missing"] is True else "missing 格式不對"
        )
    if set(entry) != _FOUND_KEYS:
        return f"欄位必須是 {', '.join(sorted(_FOUND_KEYS))}"
    stars, pushed = entry["stars"], entry["pushed_at"]
    if type(stars) is not int or stars < 0:
        return "stars 必須是非負整數"
    if not isinstance(entry["archived"], bool):
        return "archived 必須是 true 或 false"
    if not all(isinstance(entry[k], str | None) for k in ("language", "license")):
        return "language 與 license 必須是字串或 null"
    if pushed is not None:
        try:
            if not isinstance(pushed, str) or not _DATE.fullmatch(pushed):
                raise ValueError
            date.fromisoformat(pushed)
        except ValueError:
            return "pushed_at 必須是 YYYY-MM-DD 或 null"
    return None


def load(path: Path) -> dict[str, Meta]:
    """檔案不存在時回傳空的 dict。格式不對時丟出 ValueError，訊息含第一個出錯的 repo。"""
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} 必須是 {{owner/name: {{...}}}} 的物件")
    for repo, entry in data.items():
        error = _entry_error(repo, entry)
        if error:
            raise ValueError(f"{repo}：{error}")
    return data


def merge(
    previous: Mapping[str, Meta], result: FetchResult, repos: Sequence[str]
) -> dict[str, Meta]:
    """以這次的結果為準；查詢失敗的 repo 沿用先前的資料。只保留 repos 裡的 repo。"""
    merged = {}
    for repo in repos:
        if repo in result.entries:
            merged[repo] = result.entries[repo]
        elif repo in previous:
            merged[repo] = dict(previous[repo])
    return merged


def save(path: Path, data: Mapping[str, Meta]) -> None:
    """鍵依字母排序、每行一個欄位，讓每日的 git diff 只顯示變動的數字。

    寫入失敗時丟出 OSError，path 維持原樣。
    """
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(text + "\n", encoding="utf-8")
        tmp.replace(path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
