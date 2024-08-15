import pytest
import subprocess
import os
import sys

# Ensure the 'src' directory is in the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

def test_full_project_creation():
    template_dir = os.path.join(os.path.dirname(__file__), '../src/root_bricks/templates')

    # Debugging: Check if the template directory and necessary templates exist
    assert os.path.exists(template_dir), f"Template directory was not found: {template_dir}"
    assert os.path.exists(os.path.join(template_dir, 'common/README.md.j2')), "README.md.j2 template file was not found."
    assert os.path.exists(os.path.join(template_dir, 'common/.gitignore.j2')), ".gitignore.j2 template file was not found."

    result = subprocess.run(
        ['python', '-m', 'root_bricks.cli.commands'],
        input="Web Development\nReact\nDjango\nPostgreSQL\n",
        text=True,
        capture_output=True
    )

    # Print stdout and stderr for debugging
    if result.returncode != 0:
        print("Captured stdout:", result.stdout)
        print("Captured stderr:", result.stderr)

    # Assert the command executed successfully
    assert result.returncode == 0, f"Command failed with return code {result.returncode}. Check stderr for details."

    # Assert the success message is in the output
    assert "Project created successfully." in result.stdout, "Success message not found in stdout."

    # Check if the project structure is created properly
    assert os.path.exists('frontend'), "Frontend directory was not created."
    assert os.path.exists('backend'), "Backend directory was not created."
    assert os.path.exists('frontend/config.js'), "Frontend configuration file was not created."
    assert os.path.exists('backend/config.py'), "Backend configuration file was not created."
    assert os.path.exists('.venv'), "Virtual environment was not created."
    assert os.path.exists('Dockerfile'), "Dockerfile was not created."
