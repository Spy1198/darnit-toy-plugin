# SPDX-License-Identifier: Apache-2.0
"""Tests for the toy hygiene plugin: discovery, then one audit per fixture repo.

The audit tests run the installed `darnit` CLI with `-o json`, so they test the
plugin the way a user runs it, not darnit's internals.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from importlib.metadata import entry_points
from pathlib import Path

import pytest

DARNIT = str(Path(sys.executable).with_name("darnit"))


def _git_repo(root: Path, files: dict[str, str]) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    if files:
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        subprocess.run(
            ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.org",
             "commit", "-qm", "init"],
            check=True,
        )
    return root


def _audit(repo: Path) -> tuple[int, dict[str, str]]:
    proc = subprocess.run(
        [DARNIT, "audit", "--framework", "toyhygiene", "-o", "json", str(repo)],
        capture_output=True, text=True, timeout=120,
    )
    data = json.loads(proc.stdout)
    return proc.returncode, {r["id"]: r["status"] for r in data["results"]}


def test_entry_points_resolve_to_one_instance():
    impls = [ep for ep in entry_points(group="darnit.implementations") if ep.name == "toyhygiene"]
    assert len(impls) == 1
    impl = impls[0].load()()
    assert impl.name == "toyhygiene"  # must equal the entry point name
    assert impl.get_framework_config_path().is_file()

    from darnit.core.plugin import ComplianceImplementation

    assert isinstance(impl, ComplianceImplementation)

    fws = [ep for ep in entry_points(group="darnit.frameworks") if ep.name == "toyhygiene"]
    assert len(fws) == 1
    assert fws[0].load()() == impl.get_framework_config_path()


@pytest.mark.skipif(shutil.which("git") is None, reason="git is required")
def test_compliant_repo_passes_every_control(tmp_path):
    repo = _git_repo(tmp_path / "good", {
        "SECURITY.md": "Report vulnerabilities to security@example.org\n",
        "requirements.txt": "# runtime\nrequests==2.32.3\n\n-r dev.txt\n",
        "tests/test_app.py": "def test_ok():\n    pass\n",
    })
    code, status = _audit(repo)
    assert status == {"TPH-01": "PASS", "TPH-02": "PASS", "TPH-03": "PASS"}
    assert code == 0


@pytest.mark.skipif(shutil.which("git") is None, reason="git is required")
def test_noncompliant_repo_fails_every_control(tmp_path):
    repo = _git_repo(tmp_path / "bad", {
        "requirements.txt": "requests>=2\n",
        "app.py": "print('hi')\n",
    })
    code, status = _audit(repo)
    assert status == {"TPH-01": "FAIL", "TPH-02": "FAIL", "TPH-03": "FAIL"}
    assert code != 0


@pytest.mark.skipif(shutil.which("git") is None, reason="git is required")
def test_missing_requirements_is_not_a_pass(tmp_path):
    # Regression test for my own first TPH-02, which piped a missing file
    # into grep and so PASSed a repository with no requirements at all.
    repo = _git_repo(tmp_path / "empty", {})
    _, status = _audit(repo)
    assert status["TPH-02"] == "WARN"


@pytest.mark.skipif(shutil.which("git") is None, reason="git is required")
def test_untracked_test_file_does_not_count(tmp_path):
    # TPH-03 reads `git ls-files`, so a test file that is not committed is ignored.
    repo = _git_repo(tmp_path / "untracked", {"README.md": "x\n"})
    (repo / "test_scratch.py").write_text("def test_x():\n    pass\n")
    _, status = _audit(repo)
    assert status["TPH-03"] == "FAIL"
