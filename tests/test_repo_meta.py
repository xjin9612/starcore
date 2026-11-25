"""repo_meta.py 的測試。tests/fixtures/graphql/repos.json 是 GitHub GraphQL 的真實回應。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from starcore import repo_meta
from starcore.http import Request, Response
from starcore.repo_meta import FetchResult, GitHubClient, fetch, merge
from tests.test_http import Fake

FIXTURES = Path(__file__).resolve().parent / "fixtures"
REPOS = ["nginx/nginx", "NGINX/NGINX", "example-org/legacy-sync", "atom/atom"]
AT = "2026-11-25T23:45:00+00:00"
TPE = ZoneInfo("Asia/Taipei")


def recorded() -> Response:
    return Response(200, (FIXTURES / "graphql/repos.json").read_bytes())


def client(fake: Fake) -> GitHubClient:
    return GitHubClient("secret-token", transport=fake, sleep=lambda _: None)


def body(request: Request) -> Any:
    assert request.body is not None
    return json.loads(request.body)


def test_recorded_response() -> None:
    fake = Fake(recorded())
    result = fetch(client(fake), REPOS, AT, TPE)
    assert result.entries["nginx/nginx"] == {
        "stars": 33337,
        "language": "C",
        "license": "BSD-2-Clause",
        "pushed_at": "2026-11-26",  # 18:50Z 是台北的隔天
        "archived": False,
        "fetched_at": AT,
    }
    assert result.entries["atom/atom"]["archived"] is True
    assert result.entries["example-org/legacy-sync"] == {"missing": True, "fetched_at": AT}
    assert result.renamed == {"NGINX/NGINX": "nginx/nginx"}
    assert result.failed == []
    request = fake.requests[0]
    assert request.url == "https://api.github.com/graphql"
    assert request.headers["Authorization"] == "Bearer secret-token"
    assert body(request)["variables"] == {
        "o0": "nginx",
        "n0": "nginx",
        "o1": "NGINX",
        "n1": "NGINX",
        "o2": "example-org",
        "n2": "legacy-sync",
        "o3": "atom",
        "n3": "atom",
    }


def node(**change: Any) -> dict[str, Any]:
    base = {
        "nameWithOwner": "o/a",
        "stargazerCount": 1,
        "isArchived": False,
        "pushedAt": None,
        "primaryLanguage": None,
        "licenseInfo": {"spdxId": "NOASSERTION"},
    }
    return base | change


def reply(data: dict[str, Any], errors: list[dict[str, Any]] | None = None) -> Response:
    return Response(200, json.dumps({"data": data, "errors": errors or []}).encode())


def test_unknown_values_become_null() -> None:
    result = fetch(client(Fake(reply({"r0": node()}))), ["o/a"], AT, TPE)
    meta = result.entries["o/a"]
    assert (meta["license"], meta["language"], meta["pushed_at"]) == (None, None, None)
    no_license = reply({"r0": node(licenseInfo=None)})
    assert fetch(client(Fake(no_license)), ["o/a"], AT, TPE).entries["o/a"]["license"] is None


def test_other_node_errors_and_bad_nodes_fail_only_that_repo() -> None:
    errors = [{"type": "FORBIDDEN", "path": ["r1"], "message": "no"}]
    broken = {k: v for k, v in node().items() if k != "stargazerCount"}
    data = {"r0": node(), "r1": None, "r2": broken}
    result = fetch(client(Fake(reply(data, errors))), ["o/a", "o/b", "o/c"], AT, TPE)
    assert list(result.entries) == ["o/a"] and result.failed == ["o/b", "o/c"]


@pytest.mark.parametrize(
    "response",
    [
        Response(502, b""),
        Response(401, b'{"message": "Bad credentials"}'),
        Response(200, b"<html>"),
        Response(200, b'{"errors": [{"message": "rate limited"}]}'),
    ],
)
def test_failed_batch_does_not_stop_the_next(response: Response) -> None:
    second = reply({f"r{i}": node(nameWithOwner=f"o/{i + 50}") for i in range(2)})
    attempts = 3 if response.status >= 500 else 1
    fake = Fake(*[response] * attempts, second)
    repos = [f"o/{i}" for i in range(52)]
    result = fetch(client(fake), repos, AT, TPE)
    assert result.failed == repos[:50] and list(result.entries) == ["o/50", "o/51"]
    assert len(body(fake.requests[-1])["variables"]) == 4


def test_token_is_not_in_errors(caplog: pytest.LogCaptureFixture) -> None:
    fetch(client(Fake(Response(401, b""))), ["o/a"], AT, TPE)
    assert caplog.records and "secret-token" not in caplog.text


def test_merge_keeps_previous_data_for_failed_repos_and_drops_removed_articles() -> None:
    previous = {"o/a": {"stars": 1}, "o/b": {"stars": 2}, "o/gone": {"stars": 3}}
    result = FetchResult(entries={"o/a": {"stars": 10}, "o/new": {"missing": True}}, failed=["o/b"])
    merged = merge(previous, result, ["o/a", "o/b", "o/new", "o/never"])
    assert merged == {"o/a": {"stars": 10}, "o/b": {"stars": 2}, "o/new": {"missing": True}}


def test_save_and_load(tmp_path: Path) -> None:
    path = tmp_path / "repo_meta.json"
    assert repo_meta.load(path) == {}
    repo_meta.save(path, {"b/b": {"z": 1, "a": "中"}, "a/a": {}})
    assert (
        path.read_text(encoding="utf-8")
        == '{\n "a/a": {},\n "b/b": {\n  "a": "中",\n  "z": 1\n }\n}\n'
    )
    assert repo_meta.load(path) == {"a/a": {}, "b/b": {"z": 1, "a": "中"}}
    path.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="必須是"):
        repo_meta.load(path)
