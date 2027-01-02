"""Plan building + transactional apply tests."""

from __future__ import annotations

import os
import stat
from collections.abc import Callable
from pathlib import Path

import pytest

from root_bricks.core.apply import apply_plan
from root_bricks.core.model import ProjectSpec
from root_bricks.core.plan import build_plan
from root_bricks.errors import ApplyError, ConflictError, ValidationError
from root_bricks.registry import Registry


def _spec(tmp_path: Path, **kwargs) -> ProjectSpec:  # type: ignore[no-untyped-def]
    kwargs.setdefault("name", "demo-app")
    kwargs.setdefault("target_dir", tmp_path / "out")
    return ProjectSpec(**kwargs)


class TestBuildPlan:
    def test_plan_classifies_create(self, standard_registry: Registry, tmp_path: Path) -> None:
        plan = build_plan(_spec(tmp_path, bricks=("fastapi",)), standard_registry)
        assert plan.bricks == ("base", "fastapi")
        assert all(a.action == "create" for a in plan.actions)
        summary = plan.summary()
        assert summary["counts"]["create"] == len(plan.actions)
        assert summary["preset"] is None
        assert summary["variables"]["backend_port"] == 8000

    def test_plan_does_not_write(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        build_plan(_spec(tmp_path, bricks=("fastapi",)), standard_registry)
        assert not (tmp_path / "out").exists()

    def test_preset_selection(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        # Fixture versions of every preset brick so 'mern' resolves.
        make_brick("base", files={"README.md.j2": "# {{ project_name }}\n"})
        make_brick(
            "express",
            requires=("base",),
            variables=[{"name": "backend_port", "type": "int", "default": 5000}],
            files={"backend/index.js.j2": "port={{ backend_port }}\n"},
        )
        make_brick("react-vite", requires=("base",), files={"frontend/a.txt": "a"})
        make_brick("mongodb", requires=("base",), files={"db/m.txt": "m"})
        make_brick("docker", requires=("base",), files={"docker-compose.yml": "x"})
        make_brick("github-actions-ci", requires=("base",), files={".github/ci.yml": "x"})
        make_brick("testing", requires=("base",), files={"Makefile": "x"})
        plan = build_plan(_spec(tmp_path, preset="mern"), make_registry())
        assert plan.context["preset"] == "mern"
        assert plan.context["backend_port"] == 5000
        assert set(plan.bricks) >= {"base", "express", "mongodb", "docker"}

    def test_no_selection_rejected(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        with pytest.raises(ValidationError, match="no bricks selected"):
            build_plan(_spec(tmp_path), standard_registry)

    def test_bad_project_name_rejected(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        with pytest.raises(ValidationError, match="single directory"):
            build_plan(
                _spec(tmp_path, name="../escape", bricks=("base",)),
                standard_registry,
            )

    def test_duplicate_path_identical_content_deduped(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        make_brick("one", files={"shared.txt": "same\n"})
        make_brick("two", files={"shared.txt": "same\n"})
        plan = build_plan(_spec(tmp_path, bricks=("one", "two")), make_registry())
        assert [a.path for a in plan.actions] == ["shared.txt"]
        assert any("identical content" in note for note in plan.notes)

    def test_duplicate_path_different_content_conflicts(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        make_brick("one", files={"shared.txt": "one\n"})
        make_brick("two", files={"shared.txt": "two\n"})
        with pytest.raises(ConflictError, match="shared.txt"):
            build_plan(_spec(tmp_path, bricks=("one", "two")), make_registry())

    def test_classification_against_existing_target(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        target = tmp_path / "out"
        (target / "backend" / "app").mkdir(parents=True)
        (target / "README.md").write_text(
            "# demo-app\n\n\n", encoding="utf-8", newline="\n"
        )  # same as rendered
        (target / "backend" / "app" / "main.py").write_text(
            "old\n", encoding="utf-8", newline="\n"
        )
        plan = build_plan(_spec(tmp_path, bricks=("fastapi",)), standard_registry)
        by_path = {a.path: a.action for a in plan.actions}
        assert by_path["README.md"] == "unchanged"
        assert by_path["backend/app/main.py"] == "overwrite"
        assert by_path[".gitignore"] == "create"

    def test_diff(self, standard_registry: Registry, tmp_path: Path) -> None:
        target = tmp_path / "out"
        target.mkdir()
        (target / "README.md").write_text("# old\n", encoding="utf-8", newline="\n")
        plan = build_plan(_spec(tmp_path, bricks=("base",)), standard_registry)
        diff = plan.diff()
        assert "--- a/README.md" in diff
        assert "-# old" in diff
        assert "+# demo-app" in diff
        assert "--- /dev/null" in diff  # .gitignore is new


class TestApply:
    def test_apply_writes_files_and_metadata(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        plan = build_plan(
            _spec(tmp_path, bricks=("fastapi", "postgres")), standard_registry
        )
        result = apply_plan(plan)
        target = tmp_path / "out"
        assert (target / "README.md").read_text().startswith("# demo-app")
        assert "PORT = 8000" in (target / "backend/app/main.py").read_text()
        assert result.manifest_path == target / ".root-bricks" / "manifest.json"
        assert result.manifest_path.is_file()
        assert (target / ".root-bricks" / "lock.json").is_file()
        assert set(result.written) == {a.path for a in plan.actions}
        assert result.skipped == ()

    @pytest.mark.skipif(
        os.name == "nt", reason="POSIX executable mode bits are not supported on Windows"
    )
    def test_executable_mode_applied(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        make_brick("demo", files={"scripts/run.sh": "#!/bin/sh\necho hi\n"})
        plan = build_plan(_spec(tmp_path, bricks=("demo",)), make_registry())
        apply_plan(plan)
        mode = stat.S_IMODE(os.stat(tmp_path / "out/scripts/run.sh").st_mode)
        assert mode & 0o111

    def test_refuses_unmanaged_overwrite(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        target = tmp_path / "out"
        target.mkdir()
        (target / "README.md").write_text("my own readme\n")
        plan = build_plan(_spec(tmp_path, bricks=("base",)), standard_registry)
        with pytest.raises(ApplyError, match="README.md"):
            apply_plan(plan)
        # Nothing was written, including the non-conflicting file.
        assert (target / "README.md").read_text() == "my own readme\n"
        assert not (target / ".gitignore").exists()

    def test_force_overwrites(self, standard_registry: Registry, tmp_path: Path) -> None:
        target = tmp_path / "out"
        target.mkdir()
        (target / "README.md").write_text("my own readme\n")
        plan = build_plan(_spec(tmp_path, bricks=("base",)), standard_registry)
        apply_plan(plan, force=True)
        assert (target / "README.md").read_text().startswith("# demo-app")

    def test_managed_file_overwritten_without_force(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        apply_plan(
            build_plan(_spec(tmp_path, bricks=("fastapi",)), standard_registry)
        )
        plan = build_plan(
            _spec(
                tmp_path,
                bricks=("fastapi",),
                variables={"backend_port": 9000},
            ),
            standard_registry,
        )
        result = apply_plan(plan)  # no force: main.py is managed
        assert "backend/app/main.py" in result.written
        assert "README.md" in result.skipped
        assert "PORT = 9000" in (tmp_path / "out/backend/app/main.py").read_text()

    def test_user_edited_managed_file_blocks(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        apply_plan(
            build_plan(_spec(tmp_path, bricks=("fastapi",)), standard_registry)
        )
        main = tmp_path / "out/backend/app/main.py"
        main.write_text("# user edits\n")
        plan = build_plan(
            _spec(tmp_path, bricks=("fastapi",), variables={"backend_port": 9000}),
            standard_registry,
        )
        with pytest.raises(ApplyError, match="main.py"):
            apply_plan(plan)
        assert main.read_text() == "# user edits\n"

    def test_rollback_on_write_failure(
        self,
        make_brick: Callable,
        make_registry: Callable,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        make_brick(
            "demo",
            files={"a.txt": "a\n", "b.txt": "b\n", "c.txt": "c\n"},
        )
        target = tmp_path / "out"
        target.mkdir()
        (target / "a.txt").write_text("original a\n")
        plan = build_plan(_spec(tmp_path, bricks=("demo",)), make_registry())

        import root_bricks.core.apply as apply_module

        real_write = apply_module._write_file
        calls = {"count": 0}

        def failing_write(destination: Path, action) -> None:  # type: ignore[no-untyped-def]
            calls["count"] += 1
            if calls["count"] == 3:
                raise OSError("disk full (simulated)")
            real_write(destination, action)

        monkeypatch.setattr(apply_module, "_write_file", failing_write)
        with pytest.raises(ApplyError, match="rolled back"):
            apply_plan(plan, force=True)
        assert (target / "a.txt").read_text() == "original a\n"
        assert not (target / "b.txt").exists()
        assert not (target / "c.txt").exists()
        assert not (target / ".root-bricks").exists()

    def test_hooks_run_and_failure_keeps_files(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        import shlex
        import subprocess
        import sys

        args = [sys.executable, "-c", "open('hook.txt','w',encoding='utf-8').write('ok')"]
        cmd = (
            subprocess.list2cmdline(args)
            if os.name == "nt"
            else " ".join(shlex.quote(a) for a in args)
        )
        make_brick(
            "hooked",
            hooks={"post_apply": [cmd]},
            files={"a.txt": "a\n"},
        )
        plan = build_plan(_spec(tmp_path, bricks=("hooked",)), make_registry())
        result = apply_plan(plan, run_hooks=True)
        assert len(result.hooks_run) == 1
        assert result.skipped_hooks == 0
        assert (tmp_path / "out/hook.txt").read_text(encoding="utf-8") == "ok"

    def test_hooks_skipped_by_default(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        import shlex
        import subprocess
        import sys

        args = [sys.executable, "-c", "open('hook.txt','w',encoding='utf-8').write('ok')"]
        cmd = (
            subprocess.list2cmdline(args)
            if os.name == "nt"
            else " ".join(shlex.quote(a) for a in args)
        )
        make_brick(
            "hooked",
            hooks={"post_apply": [cmd]},
            files={"a.txt": "a\n"},
        )
        plan = build_plan(_spec(tmp_path, bricks=("hooked",)), make_registry())
        result = apply_plan(plan)
        assert result.hooks_run == ()
        assert result.skipped_hooks == 1
        assert not (tmp_path / "out/hook.txt").exists()

    def test_hooks_default_timeout(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        import subprocess

        from root_bricks.core.hooks import DEFAULT_HOOK_TIMEOUT, run_hooks

        seen: list[float | None] = []

        def fake_runner(*args, **kwargs):  # type: ignore[no-untyped-def]
            seen.append(kwargs.get("timeout"))
            return subprocess.CompletedProcess(args[0], 0, "", "")

        make_brick("hooked", hooks={"post_apply": ["echo hi"]}, files={"a.txt": "a\n"})
        bricks = make_registry().all()
        run_hooks(bricks, tmp_path, runner=fake_runner)
        assert seen == [DEFAULT_HOOK_TIMEOUT]
        assert DEFAULT_HOOK_TIMEOUT == 300.0

    def test_hook_failure_reports_files_remain(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        import shlex
        import subprocess
        import sys

        args = [sys.executable, "-c", "raise SystemExit(3)"]
        cmd = (
            subprocess.list2cmdline(args)
            if os.name == "nt"
            else " ".join(shlex.quote(a) for a in args)
        )
        make_brick(
            "hooked",
            hooks={"post_apply": [cmd]},
            files={"a.txt": "a\n"},
        )
        plan = build_plan(_spec(tmp_path, bricks=("hooked",)), make_registry())
        with pytest.raises(ApplyError, match="remain in place") as excinfo:
            apply_plan(plan, run_hooks=True)
        assert excinfo.value.result is not None
        assert excinfo.value.result.written == ("a.txt",)
        assert (tmp_path / "out/a.txt").exists()

    def test_hooks_can_be_disabled(
        self, make_brick: Callable, make_registry: Callable, tmp_path: Path
    ) -> None:
        import shlex
        import subprocess
        import sys

        args = [sys.executable, "-c", "raise SystemExit(3)"]
        cmd = (
            subprocess.list2cmdline(args)
            if os.name == "nt"
            else " ".join(shlex.quote(a) for a in args)
        )
        make_brick(
            "hooked",
            hooks={"post_apply": [cmd]},
            files={"a.txt": "a\n"},
        )
        plan = build_plan(_spec(tmp_path, bricks=("hooked",)), make_registry())
        result = apply_plan(plan, run_hooks=False)
        assert result.hooks_run == ()
        assert result.skipped_hooks == 1

    def test_target_is_a_file(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        target = tmp_path / "out"
        target.write_text("i am a file")
        plan = build_plan(_spec(tmp_path, bricks=("base",)), standard_registry)
        with pytest.raises(ApplyError, match="not a directory"):
            apply_plan(plan)

    def test_directory_where_file_belongs(
        self, standard_registry: Registry, tmp_path: Path
    ) -> None:
        target = tmp_path / "out"
        (target / "README.md").mkdir(parents=True)
        plan = build_plan(_spec(tmp_path, bricks=("base",)), standard_registry)
        by_path = {a.path: a.action for a in plan.actions}
        assert by_path["README.md"] == "skip"
        with pytest.raises(ApplyError, match="directory exists"):
            apply_plan(plan, force=True)
