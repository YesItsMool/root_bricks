"""Tests for the v2 scaffolding engine and built-in templates."""

import json

import pytest

from root_bricks.scaffold import (
    BUILTIN_TEMPLATES,
    ScaffoldError,
    create_project,
    doctor,
    list_templates,
    load_config,
    load_custom_template,
    package_name,
    validate_project,
    validate_project_name,
)

ALL_TEMPLATES = sorted(BUILTIN_TEMPLATES)


def test_nine_builtin_templates():
    assert len(list_templates()) == 9
    assert set(ALL_TEMPLATES) == {
        "python-package", "fastapi", "flask", "express", "react-vite",
        "mern", "ml", "cli-tool", "static-site",
    }


@pytest.mark.parametrize("template", ALL_TEMPLATES)
def test_every_template_scaffolds_and_validates(template, tmp_path):
    result = create_project(template, "demo-app", parent=tmp_path, author="Tester")
    root = result.root
    assert (root / "README.md").is_file()
    assert (root / ".gitignore").is_file()
    assert (root / "LICENSE").is_file()
    assert "MIT License" in (root / "LICENSE").read_text(encoding="utf-8")
    answers = json.loads((root / ".root-bricks.json").read_text(encoding="utf-8"))
    assert answers["template"] == template
    assert validate_project(root) == []
    for path in result.files:
        assert path.is_file()


@pytest.mark.parametrize("template", ["python-package", "cli-tool", "ml"])
def test_python_templates_compile(template, tmp_path):
    result = create_project(template, "demo-pkg", parent=tmp_path)
    for py in result.root.rglob("*.py"):
        compile(py.read_text(encoding="utf-8"), str(py), "exec")


def test_mern_frontend_backend_linked(tmp_path):
    result = create_project("mern", "shop", parent=tmp_path)
    frontend_env = (result.root / "frontend/.env.example").read_text(encoding="utf-8")
    backend_env = (result.root / "backend/.env.example").read_text(encoding="utf-8")
    assert "VITE_API_URL=http://127.0.0.1:5000" in frontend_env
    assert "PORT=5000" in backend_env
    assert "CLIENT_URL=http://127.0.0.1:5173" in backend_env
    app_jsx = (result.root / "frontend/src/App.jsx").read_text(encoding="utf-8")
    assert "/api/health" in app_jsx


def test_dry_run_writes_nothing(tmp_path):
    result = create_project("flask", "ghost", parent=tmp_path, dry_run=True)
    assert result.dry_run
    assert result.files
    assert not result.root.exists()


def test_overwrite_protection_and_force(tmp_path):
    create_project("static-site", "site", parent=tmp_path)
    with pytest.raises(ScaffoldError, match="not empty"):
        create_project("static-site", "site", parent=tmp_path)
    result = create_project("static-site", "site", parent=tmp_path, force=True)
    assert (result.root / "index.html").is_file()


@pytest.mark.parametrize("bad", ["", "  ", "a/b", "a\\b", "a:b", "CON", "nul.txt",
                                 "trailing.", "-leading", "has space"])
def test_windows_unsafe_names_rejected(bad):
    with pytest.raises(ScaffoldError):
        validate_project_name(bad)


@pytest.mark.parametrize("good", ["my-app", "my_app", "app2", "my.app"])
def test_good_names_accepted(good):
    assert validate_project_name(good) == good


def test_package_name_derivation():
    assert package_name("my-app") == "my_app"
    assert package_name("2cool") == "app_2cool"


def test_unknown_template_and_license_errors(tmp_path):
    with pytest.raises(ScaffoldError, match="Unknown template"):
        create_project("nope", "x", parent=tmp_path)
    with pytest.raises(ScaffoldError, match="Unknown license"):
        create_project("flask", "x", parent=tmp_path, license_name="BSD")


def test_license_none_skips_license_file(tmp_path):
    result = create_project("flask", "nolicense", parent=tmp_path, license_name="none")
    assert not (result.root / "LICENSE").exists()


def test_git_init(tmp_path):
    result = create_project("static-site", "gitsite", parent=tmp_path, git=True)
    # git may be absent on some CI images; then a note explains the skip.
    assert (result.root / ".git").is_dir() or any(
        "git not found" in n for n in result.notes
    )


def test_custom_template(tmp_path):
    custom = tmp_path / "my-template"
    (custom / "files" / "src").mkdir(parents=True)
    (custom / "template.json").write_text(
        json.dumps({"name": "mine", "description": "My template"}), encoding="utf-8"
    )
    (custom / "files" / "README.md").write_text("# __PROJECT_NAME__\n", encoding="utf-8")
    (custom / "files" / "src" / "main.py").write_text(
        'print("__PACKAGE_NAME__")\n', encoding="utf-8"
    )
    template = load_custom_template(custom)
    assert template.name == "mine"
    result = create_project("", "cool-thing", parent=tmp_path / "out",
                            custom_template_dir=custom)
    assert "# cool-thing" in (result.root / "README.md").read_text(encoding="utf-8")
    assert 'print("cool_thing")' in (
        result.root / "src/main.py"
    ).read_text(encoding="utf-8")


def test_custom_template_bad_format(tmp_path):
    with pytest.raises(ScaffoldError, match="template.json"):
        load_custom_template(tmp_path)


def test_config_loading(tmp_path, monkeypatch):
    cfg = tmp_path / "root-bricks.json"
    cfg.write_text(json.dumps({"author": "Mulchand", "license": "Apache-2.0"}),
                   encoding="utf-8")
    assert load_config(cfg)["author"] == "Mulchand"
    monkeypatch.chdir(tmp_path)
    assert load_config()["license"] == "Apache-2.0"
    with pytest.raises(ScaffoldError, match="not found"):
        load_config(tmp_path / "missing.json")


def test_doctor_rows():
    rows = doctor()
    checks = {name: ok for name, ok, _ in rows}
    assert checks["Python >= 3.10"]
    assert checks["Built-in templates"]


def test_validate_detects_problems(tmp_path):
    (tmp_path / "bad.json").write_text("{nope", encoding="utf-8")
    (tmp_path / "bad.py").write_text("def broken(:\n", encoding="utf-8")
    problems = validate_project(tmp_path)
    assert any("README" in p for p in problems)
    assert any("invalid JSON" in p for p in problems)
    assert any("syntax error" in p for p in problems)
    assert validate_project(tmp_path / "missing") != []
