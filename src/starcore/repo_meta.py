"""用 GitHub GraphQL 抓取文章的 repo 資訊。格式見 docs/DEVELOPMENT.md「repo 資訊」。"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from starcore.http import Transport, TransportError, post_json, send, urllib_transport

GRAPHQL_URL = "https://api.github.com/graphql"
# 每個 GraphQL 請求查詢的 repo 數。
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


def _meta(node: Mapping[str, Any], fetched_at: str, tz: ZoneInfo) -> Meta:
    pushed = node.get("pushedAt")
    license_id = (node.get("licenseInfo") or {}).get("spdxId")
    return {
        "stars": node["stargazerCount"],
        "language": (node.get("primaryLanguage") or {}).get("name"),
        "license": None if license_id in (None, NO_ASSERTION) else license_id,
        "pushed_at": (
            datetime.fromisoformat(pushed).astimezone(tz).date().isoformat() if pushed else None
        ),
        "archived": node["isArchived"],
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
        """回傳回應的 JSON（含 data 與 errors）。

        HTTP 不是 200、不是 JSON 或沒有 data 時丟出 GraphQLError。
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
        if not isinstance(body, dict) or not isinstance(body.get("data"), dict):
            messages = [str(e.get("message")) for e in (body or {}).get("errors", [])]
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
        errors: dict[str, str] = {}
        for error in body.get("errors") or []:
            path = error.get("path") or []
            if path and isinstance(path[0], str):
                errors.setdefault(path[0], str(error.get("type") or error.get("message")))
        for i, repo in enumerate(batch):
            alias = f"r{i}"
            node = body["data"].get(alias)
            if isinstance(node, dict):
                try:
                    result.entries[repo] = _meta(node, fetched_at, tz)
                except KeyError, TypeError, ValueError:
                    log.warning("%s：回應格式不對", repo)
                    result.failed.append(repo)
                    continue
                if node.get("nameWithOwner") != repo:
                    result.renamed[repo] = str(node.get("nameWithOwner"))
            elif errors.get(alias) == NOT_FOUND:
                result.entries[repo] = {"missing": True, "fetched_at": fetched_at}
            else:
                log.warning("%s：查詢失敗（%s）", repo, errors.get(alias, "沒有資料"))
                result.failed.append(repo)
    return result


def load(path: Path) -> dict[str, Meta]:
    """檔案不存在時回傳空的 dict。格式不對時丟出 ValueError。"""
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(v, dict) for v in data.values()):
        raise ValueError(f"{path} 必須是 {{owner/name: {{...}}}} 的物件")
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
    """鍵依字母排序、每行一個欄位，讓每日的 git diff 只顯示變動的數字。"""
    text = json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text + "\n", encoding="utf-8")
    tmp.replace(path)
