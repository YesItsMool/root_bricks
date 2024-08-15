import pytest
from src.root_bricks.utils.env_setup import setup_environment

def test_setup_environment(mock_subprocess_run):
    details = {
        'project_name': 'TestProject',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'environment': 'development'
    }

    setup_environment(details)

    mock_subprocess_run.assert_called()  # Check if subprocess.run was called
    assert mock_subprocess_run.call_count > 0
