import os
from unittest.mock import patch, MagicMock
from src.root_bricks.cli.interactive import interactive_setup

@patch('builtins.input', side_effect=['TestProject', '1', '1', '1', '1'])
@patch('subprocess.run')
@patch('os.chdir')
@patch('src.root_bricks.utils.template_renderer.render_template')
@patch('src.root_bricks.core.project_generator.generate_project')
def test_interactive_setup(mock_generate_project, mock_render_template, mock_chdir, mock_subprocess_run, mock_input):
    # Simulate successful command execution
    def subprocess_run_side_effect(cmd, *args, **kwargs):
        if 'django-admin' in cmd:
            if not os.path.exists('mydjangoapp'):
                os.makedirs('mydjangoapp')
        return MagicMock(returncode=0)

    mock_subprocess_run.side_effect = subprocess_run_side_effect
    mock_render_template.return_value = None  # Avoid TemplateNotFound errors

    # Add detailed debugging
    print("Debug: Starting interactive_setup")
    interactive_setup()  # Run the interactive setup function
    print("Debug: Finished interactive_setup")
    print(f"Debug: generate_project called: {mock_generate_project.called}")

    # Ensure the generate_project function was called
    assert mock_generate_project.called, "Expected generate_project to be called, but it was not."

@patch('builtins.input', side_effect=['TestProject', '1', '1', '1', '1'])
@patch('subprocess.run')
@patch('os.chdir')
@patch('src.root_bricks.utils.template_renderer.render_template')
@patch('src.root_bricks.core.project_generator.generate_project')
def test_interactive_setup_django_directory_exists(mock_generate_project, mock_render_template, mock_chdir, mock_subprocess_run, mock_input, tmpdir):
    # Use a temporary directory for this test
    temp_dir = tmpdir.mkdir("test_django")

    # Simulate the project directory already existing
    project_dir = temp_dir.mkdir('mydjangoapp')

    def subprocess_run_side_effect(cmd, *args, **kwargs):
        if 'django-admin' in cmd:
            if not os.path.exists(project_dir):
                os.makedirs(project_dir)
        return MagicMock(returncode=0)

    mock_subprocess_run.side_effect = subprocess_run_side_effect
    mock_render_template.return_value = None  # Avoid TemplateNotFound errors

    # Add detailed debugging
    print("Debug: Starting interactive_setup with existing directory")
    interactive_setup()
    print("Debug: Finished interactive_setup")
    print(f"Debug: generate_project called: {mock_generate_project.called}")

    # Ensure that generate_project was called correctly
    assert mock_generate_project.called, "Expected generate_project to be called, but it was not."
