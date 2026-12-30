"""site workflow 的 commit、檢查與部署步驟。"""

from __future__ import annotations

import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from tests.test_notify import commit, git

SITE = Path(__file__).parent.parent / ".github" / "workflows" / "site.yml"


def test_push_tolerates_uncommitted_changes() -> None:
    """工作區有未 commit 的變動時，沒有 --autostash 的 git pull --rebase 會失敗。"""
    pulls = [line for line in SITE.read_text(encoding="utf-8").splitlines() if "git pull" in line]
    assert pulls
    assert all("--rebase --autostash" in line for line in pulls)


def _job(name: str) -> str:
    text = SITE.read_text(encoding="utf-8")
    found = re.search(rf"(?ms)^  {name}:\n(.*?)(?=^  \S|\Z)", text)
    assert found
    return found[1]


def test_every_job_uses_the_commit_that_was_checked() -> None:
    """後續 job 使用檢查過的 commit，通知範圍仍由原始 push 決定。"""
    assert "sha: ${{ steps.checked.outputs.sha }}" in _job("check")
    for name in ("meta", "build", "notify"):
        assert re.findall(r"^ +ref: (.+)$", _job(name), re.M) == ["${{ needs.check.outputs.sha }}"]
    notify = _job("notify")
    assert "needs: [check, deploy]" in notify
    assert "fetch-depth: 0" in notify
    assert "BEFORE: ${{ github.event.before }}" in notify
    assert "AFTER: ${{ github.sha }}" in notify


@pytest.fixture
def clone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """(origin, 檢查過的 commit 的工作目錄)。"""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    origin, work = tmp_path / "origin", tmp_path / "work"
    origin.mkdir()
    git(origin, "init", "-q", "-b", "main")
    (origin / "repo_meta.json").write_text("{}", encoding="utf-8")
    (origin / "article.md").write_text("checked", encoding="utf-8")
    checked = commit(origin, "checked")
    git(tmp_path, "clone", "-q", str(origin), str(work))
    git(work, "checkout", "-q", checked)
    return origin, work


def _run_step(job: str, name: str, work: Path) -> subprocess.CompletedProcess[str]:
    step = _job(job).split(f"name: {name}\n")[1].split("\n      - ")[0].split("\n      # ")[0]
    script = textwrap.dedent(step.split("run: |\n")[1])
    env = {
        "PATH": f"{work.parent}/bin:/usr/bin:/bin",
        "GITHUB_REF_NAME": "main",
        "GIT_CONFIG_GLOBAL": "/dev/null",
    }
    return subprocess.run(
        ["bash", "-e", "-c", script], cwd=work, env=env, capture_output=True, text=True
    )


def test_build_takes_only_the_repo_data_from_the_branch(clone: tuple[Path, Path]) -> None:
    """檢查過的 commit 之後，分支上有 meta 寫入的 repo 資訊與沒檢查過的文章。"""
    origin, work = clone
    (origin / "repo_meta.json").write_text('{"o/a": {}}', encoding="utf-8")
    (origin / "article.md").write_text("unchecked", encoding="utf-8")
    commit(origin, "newer")
    assert _run_step("build", "取得最新的 repo_meta.json", work).returncode == 0
    assert (work / "repo_meta.json").read_text(encoding="utf-8") == '{"o/a": {}}'
    assert (work / "article.md").read_text(encoding="utf-8") == "checked"


@pytest.mark.parametrize("job", ["meta", "build"])
@pytest.mark.parametrize(("changed", "code"), [("article.md", 1), ("repo_meta.json", 0)])
def test_rerun_of_an_old_run_does_not_go_back(
    clone: tuple[Path, Path], job: str, changed: str, code: int
) -> None:
    """只重跑失敗的 job 時，sha 是當時檢查的：main 有較新的文章就不部署。"""
    origin, work = clone
    (origin / changed).write_text("newer", encoding="utf-8")
    commit(origin, "newer")
    name = "確認重跑時 main 沒有較新的內容"
    assert _run_step(job, name, work).returncode == code
    assert "attempt: ${{ github.run_attempt }}" in _job("check")
    step = _job(job).split(f"name: {name}\n")[1]
    assert step.lstrip().startswith("if: ${{ needs.check.outputs.attempt != github.run_attempt }}")


def test_rerun_of_meta_pushes_onto_the_repo_data_of_the_branch(clone: tuple[Path, Path]) -> None:
    """第一次執行已 push 取得的部分再失敗：重跑時從 main 現有的 repo_meta.json 更新。"""
    origin, work = clone
    git(origin, "config", "receive.denyCurrentBranch", "ignore")
    (origin / "repo_meta.json").write_text('{"o/a": 1}', encoding="utf-8")
    commit(origin, "partial")
    commands = work.parent / "bin"
    commands.mkdir()
    for name, line in (("uv", "echo Asia/Taipei"), ("sleep", ":")):
        (commands / name).write_text(f"#!/bin/sh\n{line}\n", encoding="utf-8")
        (commands / name).chmod(0o755)
    assert _run_step("meta", "確認重跑時 main 沒有較新的內容", work).returncode == 0
    (work / "repo_meta.json").write_text('{"o/a": 2, "o/b": 1}', encoding="utf-8")
    pushed = _run_step("meta", "commit 並 push repo_meta.json", work)
    assert pushed.returncode == 0, pushed.stdout + pushed.stderr
    assert git(origin, "show", "main:repo_meta.json") == '{"o/a": 2, "o/b": 1}'


def test_each_attempt_deploys_the_site_it_uploaded() -> None:
    """重跑失敗的 job 時會再上傳一次：同一次執行裡兩個檔案同名時，deploy-pages 會失敗。"""
    assert "          name: github-pages-${{ github.run_attempt }}\n" in _job("build")
    name = "          artifact_name: github-pages-${{ needs.build.outputs.attempt }}\n"
    assert name in _job("deploy")


def test_deploy_does_not_reuse_the_site_of_an_earlier_attempt() -> None:
    """只重跑 deploy 時沒有重新建置，不部署上一次的網站。"""
    assert "attempt: ${{ github.run_attempt }}" in _job("build")
    deploy = _job("deploy")
    guard = deploy.index("if: ${{ needs.build.outputs.attempt != github.run_attempt }}")
    assert guard < deploy.index("exit 1") < deploy.index("uses: actions/deploy-pages@")


@pytest.mark.parametrize("bom", [b"", b"\xef\xbb\xbf"], ids=["plain", "bom"])
def test_commit_step_reads_the_config_the_program_accepts(tmp_path: Path, bom: bytes) -> None:
    """commit 日期用的時區與程式讀同一個 config.toml：開頭有 BOM 時也讀得到。"""
    [command] = re.findall(r"uv run --no-dev python -c '(.+)'\)", _job("meta"))
    (tmp_path / "config.toml").write_bytes(bom + '# 註解\n[site]\ntimezone = "UTC"\n'.encode())
    done = subprocess.run(
        [sys.executable, "-c", command], cwd=tmp_path, capture_output=True, text=True
    )
    assert (done.returncode, done.stdout) == (0, "UTC\n"), done.stderr
