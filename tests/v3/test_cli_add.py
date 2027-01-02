"""Tests for ``root-bricks add`` (additive brick composition)."""

from __future__ import annotations

import json
from pathlib import Path

from root_bricks.cli import main
from root_bricks.core.manifest import read_lockfile, read_manifest


def _create(tmp_path: Path, name: str, *extra: str) -> Path:
    rc = main(["create", name, *extra, "-o", str(tmp_path), "--yes"])
    assert rc == 0
    return tmp_path / name


def test_add_redis_to_fastapi_api(tmp_path: Path, capsys) -> None:
    target = _create(tmp_path, "svc", "--preset", "fastapi-api")
    capsys.readouterr()

    rc = main(["add", "redis", "-C", str(target), "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["command"] == "add"
    assert payload["applied"] is True
    assert payload["added_bricks"] == ["redis"]
    assert "redis" in payload["resolved_bricks"]

    manifest = read_manifest(target)
    assert manifest is not None
    assert "redis" in {b["name"] for b in manifest["bricks"]}
    lock = read_lockfile(target)
    assert lock is not None
    assert (target / "backend" / "app" / "core" / "cache.py").is_file()


def test_add_dry_run_and_diff_write_nothing(tmp_path: Path, capsys) -> None:
    target = _create(tmp_path, "svc", "--preset", "fastapi-api")
    before = (target / ".root-bricks" / "manifest.json").read_text(encoding="utf-8")
    capsys.readouterr()

    rc = main(["add", "redis", "-C", str(target), "--dry-run", "--json"])
    assert rc == 0
    dry = json.loads(capsys.readouterr().out)
    assert dry["dry_run"] is True
    assert dry["applied"] is False
    assert (target / ".root-bricks" / "manifest.json").read_text(
        encoding="utf-8"
    ) == before
    assert not (target / "backend" / "app" / "core" / "cache.py").exists()

    rc = main(["add", "redis", "-C", str(target), "--diff", "--json"])
    assert rc == 0
    diff_data = json.loads(capsys.readouterr().out)
    assert diff_data["applied"] is False
    assert "cache.py" in diff_data["diff"]


def test_add_idempotent_when_already_present(tmp_path: Path, capsys) -> None:
    target = _create(tmp_path, "svc", "--preset", "fastapi-api")
    capsys.readouterr()

    rc = main(["add", "fastapi", "-C", str(target), "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["added_bricks"] == []


def test_add_conflict_exits_4(tmp_path: Path, capsys) -> None:
    target = _create(tmp_path, "svc", "--preset", "fastapi-api")
    capsys.readouterr()

    rc = main(["add", "express", "-C", str(target), "--json"])
    assert rc == 4
    err = json.loads(capsys.readouterr().out)
    assert err["exit_code"] == 4


def test_add_orphan_detection_and_prune(tmp_path: Path, capsys) -> None:
    target = _create(tmp_path, "api", "--brick", "express")
    mem_repo = target / "backend" / "src" / "repositories" / "memory-items.js"
    assert mem_repo.is_file()
    capsys.readouterr()

    # Without --prune, orphan is warned and kept on disk.
    rc = main(["add", "postgres", "-C", str(target), "--dry-run", "--json"])
    assert rc == 0
    dry = json.loads(capsys.readouterr().out)
    assert "backend/src/repositories/memory-items.js" in dry["orphaned"]
    assert mem_repo.is_file()

    # With --prune, unmodified managed orphan is removed cleanly.
    rc = main(["add", "postgres", "-C", str(target), "--prune", "--json"])
    assert rc == 0
    applied = json.loads(capsys.readouterr().out)
    assert "backend/src/repositories/memory-items.js" in applied["pruned"]
    assert not mem_repo.exists()


def test_add_refuses_user_edited_file_without_force(tmp_path: Path, capsys) -> None:
    target = _create(tmp_path, "svc", "--preset", "fastapi-api")
    env_file = target / ".env.example"
    env_file.write_text("# user edited\n", encoding="utf-8", newline="\n")
    capsys.readouterr()

    rc = main(["add", "redis", "-C", str(target), "--json"])
    assert rc == 1
    assert env_file.read_text(encoding="utf-8") == "# user edited\n"

    rc = main(["add", "redis", "-C", str(target), "--force", "--json"])
    assert rc == 0
    assert "REDIS_URL" in env_file.read_text(encoding="utf-8")


def test_add_unknown_and_missing_manifest(tmp_path: Path, capsys) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    rc = main(["add", "redis", "-C", str(empty), "--json"])
    assert rc == 3
    capsys.readouterr()

    target = _create(tmp_path, "svc", "--preset", "fastapi-api")
    capsys.readouterr()
    rc = main(["add", "mern", "-C", str(target), "--json"])
    assert rc == 1
    err = json.loads(capsys.readouterr().out)
    assert "preset" in err["error"].lower()


def test_add_hooks_opt_in_and_conflict(tmp_path: Path, monkeypatch, capsys) -> None:
    import os
    import shlex
    import subprocess
    import sys

    args = [sys.executable, "-c", "open('add-hook.txt','w',encoding='utf-8').write('ok')"]
    cmd = (
        subprocess.list2cmdline(args)
        if os.name == "nt"
        else " ".join(shlex.quote(a) for a in args)
    )
    bricks_root = tmp_path / "local-bricks"
    hooked = bricks_root / "hooked"
    (hooked / "files").mkdir(parents=True)
    (hooked / "brick.toml").write_text(
        '[brick]\nname = "hooked"\nversion = "0.1.0"\ncategory = "addon"\n'
        'description = "Hooked addon"\n\n'
        f"[hooks]\npost_apply = [{json.dumps(cmd)}]\n",
        encoding="utf-8",
    )
    (hooked / "files" / "addon.txt").write_text("addon\n", encoding="utf-8")
    monkeypatch.setenv("ROOT_BRICKS_BRICK_PATHS", str(bricks_root))

    target = _create(tmp_path, "svc", "--preset", "fastapi-api")
    capsys.readouterr()

    # Conflicting flags exit 2.
    rc = main(["add", "hooked", "-C", str(target), "--allow-hooks", "--no-hooks"])
    assert rc == 2
    assert "cannot combine" in capsys.readouterr().err

    # Default skips hooks and records skipped_hooks + note.
    rc = main(["add", "hooked", "-C", str(target), "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["hooks_run"] == []
    assert payload["skipped_hooks"] == 1
    assert any("--allow-hooks" in note for note in payload["notes"])
    assert not (target / "add-hook.txt").exists()

    # Adding a second hooked brick with --allow-hooks executes the hook.
    hooked2 = bricks_root / "hooked2"
    (hooked2 / "files").mkdir(parents=True)
    (hooked2 / "brick.toml").write_text(
        '[brick]\nname = "hooked2"\nversion = "0.1.0"\ncategory = "addon"\n'
        'description = "Hooked addon 2"\n\n'
        f"[hooks]\npost_apply = [{json.dumps(cmd)}]\n",
        encoding="utf-8",
    )
    (hooked2 / "files" / "addon2.txt").write_text("addon2\n", encoding="utf-8")

    rc = main(["add", "hooked2", "-C", str(target), "--allow-hooks", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload["hooks_run"]) == 2
    assert payload["skipped_hooks"] == 0
    assert (target / "add-hook.txt").read_text(encoding="utf-8") == "ok"
