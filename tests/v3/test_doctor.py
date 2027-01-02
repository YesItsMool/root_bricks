"""Tests for cli.doctor: report structure, rendering, project checks."""

import hashlib
import json

import pytest

from root_bricks.cli.doctor import (
    Check,
    DoctorReport,
    lockfile_entries,
    project_checks,
    run_doctor,
)


@pytest.fixture(autouse=True)
def isolated_config(tmp_path, monkeypatch):
    monkeypatch.setenv("ROOT_BRICKS_CONFIG", str(tmp_path / "config" / "config.toml"))


def test_run_doctor_structure():
    report = run_doctor()
    names = [check.name for check in report.checks]
    for expected in ("Python >= 3.10", "jinja2", "pyyaml", "git", "node",
                     "docker", "Builtin brick registry",
                     "Config directory writable"):
        assert expected in names
    assert all(check.status in {"ok", "warn", "fail"} for check in report.checks)
    assert isinstance(report.ok, bool)
    data = report.to_dict()
    json.dumps(data)  # JSON-serialisable
    assert data["ok"] is report.ok
    assert len(data["checks"]) == len(report.checks)


def test_render_contains_toolchain_check_and_marks():
    report = DoctorReport(checks=[
        Check("Python >= 3.10", "ok", "3.12.3"),
        Check("docker", "warn", "not found"),
    ])
    text = report.render()
    assert "toolchain check" in text
    assert "[ok" in text and "[warn]" in text
    assert report.ok is True
    assert report.warnings == 1


def test_report_not_ok_on_failure():
    report = DoctorReport(checks=[Check("jinja2", "fail", "missing")])
    assert report.ok is False
    assert report.failures == 1
    assert "failed" in report.render()


def _make_project(tmp_path, *, tamper=False):
    project = tmp_path / "proj"
    (project / ".root-bricks").mkdir(parents=True)
    (project / "README.md").write_text("# proj\n", encoding="utf-8", newline="\n")
    digest = hashlib.sha256(b"# proj\n").hexdigest()
    if tamper:
        digest = "0" * 64
    (project / ".root-bricks" / "manifest.json").write_text(
        json.dumps({"project_name": "proj", "bricks": [{"name": "base"}],
                    "root_bricks_version": "0.3.0.dev0"}),
        encoding="utf-8",
    )
    (project / ".root-bricks" / "lock.json").write_text(
        json.dumps({"files": [{"path": "README.md", "sha256": digest,
                               "brick": "base"}]}),
        encoding="utf-8",
    )
    return project


def test_project_checks_ok(tmp_path):
    checks = project_checks(_make_project(tmp_path))
    assert [check.status for check in checks] == ["ok", "ok"]
    assert "proj" in checks[0].detail


def test_project_checks_hash_mismatch_fails(tmp_path):
    checks = project_checks(_make_project(tmp_path, tamper=True))
    assert checks[-1].status == "fail"
    assert "README.md" in checks[-1].detail


def test_project_checks_missing_manifest_fails(tmp_path):
    checks = project_checks(tmp_path)
    assert len(checks) == 1
    assert checks[0].status == "fail"


def test_run_doctor_with_project(tmp_path):
    report = run_doctor(_make_project(tmp_path))
    names = [check.name for check in report.checks]
    assert "Project manifest" in names
    assert "Lockfile hashes" in names


def test_lockfile_entries_shapes():
    entry = {"path": "a.txt", "sha256": "abc", "brick": "base"}
    assert lockfile_entries({"files": [entry]}) == [entry]
    assert lockfile_entries([entry]) == [entry]
    assert lockfile_entries({"a.txt": "abc"}) == [{"path": "a.txt", "sha256": "abc"}]
    assert lockfile_entries({"a.txt": {"sha256": "abc"}}) == [
        {"path": "a.txt", "sha256": "abc"}
    ]
    assert lockfile_entries("junk") == []
