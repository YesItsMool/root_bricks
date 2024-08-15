import pytest
import os
from src.root_bricks.utils.file_ops import create_project_structure, link_frontend_backend

@pytest.mark.parametrize("frontend,backend", [
    ("React", "Django"),
    ("Vue", "Express"),
])
def test_create_project_structure(frontend, backend, mock_subprocess_run):
    details = {
        'project_name': 'TestProject',
        'frontend': frontend,
        'backend': backend,
        'database': 'PostgreSQL'
    }

    create_project_structure(details)
    link_frontend_backend(details['frontend'], details['backend'])

    # Check if directories are created
    assert os.path.exists('frontend')
    assert os.path.exists('backend')

def test_link_frontend_backend(mock_subprocess_run):
    link_frontend_backend('React', 'Django')
    # Check if the linking function ran successfully
    mock_subprocess_run.assert_called()
