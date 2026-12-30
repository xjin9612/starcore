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
    query = body(request)["query"]
    for i in range(len(REPOS)):
        assert f"r{i}: repository(owner: $o{i}, name: $n{i})" in query
    fields = ["nameWithOwner", "stargazerCount", "isArchived", "pushedAt"]
    fields += ["primaryLanguage { name }", "licenseInfo { spdxId }"]
    assert all(f in query for f in fields)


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


def test_partial_errors_keep_previous_data_for_affected_repos() -> None:
    errors = [
        {"type": "INTERNAL", "path": ["r0", "primaryLanguage"]},
        {"type": "NOT_FOUND", "path": ["r1", "licenseInfo"]},
    ]
    data = {"r0": node(), "r1": None, "r2": node(nameWithOwner="o/c")}
    repos = ["o/a", "o/b", "o/c"]
    result = fetch(client(Fake(reply(data, errors))), repos, AT, TPE)
    assert result.failed == ["o/a", "o/b"]
    assert list(result.entries) == ["o/c"]
    old = {"o/a": FOUND, "o/b": FOUND}
    assert merge(old, result, repos) == {**old, "o/c": result.entries["o/c"]}


@pytest.mark.parametrize("field", ["primaryLanguage", "licenseInfo", "pushedAt"])
def test_missing_nullable_field_fails(field: str) -> None:
    incomplete = node()
    del incomplete[field]
    result = fetch(client(Fake(reply({"r0": incomplete}))), ["o/a"], AT, TPE)
    assert result.failed == ["o/a"]


@pytest.mark.parametrize(
    "change",
    [
        {"licenseInfo": "MIT"},
        {"licenseInfo": {}},
        {"primaryLanguage": {}},
        {"licenseInfo": {"spdxId": 1}},
        {"primaryLanguage": ["C"]},
        {"stargazerCount": "many"},
        {"stargazerCount": True},
        {"stargazerCount": -1},
        {"isArchived": "no"},
        {"pushedAt": 1},
        {"pushedAt": "yesterday"},
        {"nameWithOwner": None},
    ],
)
def test_malformed_node_fails_only_that_repo(change: dict[str, Any]) -> None:
    data = {"r0": node(**change), "r1": node(nameWithOwner="o/b")}
    result = fetch(client(Fake(reply(data))), ["o/a", "o/b"], AT, TPE)
    assert result.failed == ["o/a"] and list(result.entries) == ["o/b"]


def test_malformed_error_entries_are_ignored() -> None:
    errors: list[Any] = [{"type": "NOT_FOUND", "path": "r0"}, {"type": "NOT_FOUND", "path": [0]}]
    result = fetch(client(Fake(reply({"r0": None}, errors))), ["o/a"], AT, TPE)
    assert result.failed == ["o/a"] and result.entries == {}


@pytest.mark.parametrize(
    "response",
    [
        Response(502, b""),
        Response(401, b'{"message": "Bad credentials"}'),
        Response(200, b"<html>"),
        Response(200, b'{"errors": [{"message": "rate limited"}]}'),
        Response(200, b"[1]"),
        Response(200, b'"oops"'),
        Response(200, b'{"data": null, "errors": null}'),
        Response(200, b'{"errors": ["boom"]}'),
        Response(200, b'{"data": {"r0": null}, "errors": ["boom"]}'),
        Response(200, b'{"data": {"r0": null}, "errors": {"message": "x"}}'),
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


FOUND = {
    "stars": 1,
    "language": "C",
    "license": None,
    "pushed_at": "2026-11-24",
    "archived": False,
    "fetched_at": AT,
}


def test_save_and_load(tmp_path: Path) -> None:
    path = tmp_path / "repo_meta.json"
    assert repo_meta.load(path) == {}
    data = {"b/b": FOUND, "a/a": {"missing": True, "fetched_at": AT}}
    repo_meta.save(path, data)
    text = path.read_text(encoding="utf-8")
    assert text.startswith('{\n "a/a": {\n  "fetched_at"') and text.endswith("\n }\n}\n")
    assert repo_meta.load(path) == data


def test_failed_save_keeps_the_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "repo_meta.json"
    path.write_text("{}\n", encoding="utf-8")

    def broken(self: Path, *args: Any, **kwargs: Any) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(Path, "replace", broken)
    with pytest.raises(OSError, match="disk full"):
        repo_meta.save(path, {"a/a": FOUND})
    assert path.read_text(encoding="utf-8") == "{}\n" and list(tmp_path.iterdir()) == [path]


def test_fixture_repo_meta_is_valid() -> None:
    assert len(repo_meta.load(FIXTURES / "repo_meta.json")) == 10


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ([], "必須是 {owner/name: {...}} 的物件"),
        ({"nginx": FOUND}, "nginx：鍵必須是 owner/name"),
        ({"o/a": 1}, "o/a：必須是物件"),
        ({"o/a": FOUND | {"stars": "abc"}}, "stars 必須是非負整數"),
        ({"o/a": FOUND | {"stars": True}}, "stars 必須是非負整數"),
        ({"o/a": FOUND | {"stars": -1}}, "stars 必須是非負整數"),
        ({"o/a": FOUND | {"license": ["MIT"]}}, "language 與 license 必須是字串或 null"),
        ({"o/a": FOUND | {"archived": "yes"}}, "archived 必須是 true 或 false"),
        ({"o/a": FOUND | {"language": 1}}, "language 與 license 必須是字串或 null"),
        ({"o/a": FOUND | {"pushed_at": "2026/11/24"}}, "pushed_at 必須是 YYYY-MM-DD"),
        ({"o/a": FOUND | {"pushed_at": "2026-02-30"}}, "pushed_at 必須是 YYYY-MM-DD"),
        ({"o/a": FOUND | {"fetched_at": 123}}, "fetched_at 必須是含時區的 ISO 8601 時間"),
        ({"o/a": FOUND | {"fetched_at": "2026-11-25T00:00:00"}}, "fetched_at 必須是含時區"),
        ({"o/a": FOUND | {"extra": 1}}, "欄位必須是"),
        ({"o/a": {k: v for k, v in FOUND.items() if k != "stars"}}, "欄位必須是"),
        ({"o/a": {"missing": False, "fetched_at": AT}}, "missing 格式不對"),
        ({"o/a": {"missing": True, "fetched_at": AT, "stars": 1}}, "missing 格式不對"),
    ],
)
def test_load_rejects_malformed_entries(tmp_path: Path, data: Any, message: str) -> None:
    path = tmp_path / "repo_meta.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError) as e:
        repo_meta.load(path)
    assert message in str(e.value)
