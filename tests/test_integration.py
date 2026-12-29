import os
import subprocess
import sys
from unittest.mock import patch

# conftest.py mocks subprocess.run for every test; capture the real one at
# import time (before the fixture patches it) for this end-to-end test.
_real_run = subprocess.run

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def test_full_project_creation(tmp_path):
    template_dir = os.path.join(REPO_ROOT, 'src/root_bricks/templates')
    assert os.path.exists(os.path.join(template_dir, 'common/README.md.j2'))
    assert os.path.exists(os.path.join(template_dir, 'common/.gitignore.j2'))

    # The CLI is argparse-based (non-interactive). It needs both the repo
    # root (for `root_bricks...` imports) and src/ (for
    # `root_bricks...`) on PYTHONPATH until the package is installed.
    env = dict(os.environ)
    env['PYTHONPATH'] = os.pathsep.join([REPO_ROOT, os.path.join(REPO_ROOT, 'src')])

    with patch('subprocess.run', wraps=_real_run):
        result = subprocess.run(
            [sys.executable, '-m', 'root_bricks.cli.commands',
             '--project_name', 'MyProject',
             '--frontend', 'React',
             '--backend', 'Django',
             '--database', 'PostgreSQL',
             '--environment', 'development'],
            text=True,
            capture_output=True,
            cwd=tmp_path,
            env=env,
            timeout=180,
        )

    assert result.returncode == 0, (
        f"Command failed with return code {result.returncode}.\n"
        f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}")
    assert "Project created successfully." in result.stdout

    project = tmp_path / 'MyProject'
    assert (project / 'README.md').exists()
    assert (project / 'frontend' / 'src' / 'config.js').exists()
    assert (project / 'backend' / 'settings.py').exists()
    assert (project / 'backend' / 'urls.py').exists()
    assert (project / 'backend' / 'postgres-config.py').exists()
    assert (project / 'frontend' / 'proxy.conf.json').exists()
