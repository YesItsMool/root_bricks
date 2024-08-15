from unittest.mock import patch, mock_open
import src.root_bricks.utils.template_renderer as renderer

@patch('builtins.open', new_callable=mock_open)
@patch('os.makedirs')
def test_render_template(mock_makedirs, mock_open_file):
    details = {'project_name': 'TestProject'}
    env = renderer.Environment(loader=renderer.FileSystemLoader('/'), autoescape=True)
    renderer.render_template(env, 'template.j2', details, 'output.txt')

    mock_makedirs.assert_called_once()
    mock_open_file.assert_called_once_with('output.txt', 'w')

@patch('builtins.open', new_callable=mock_open)
@patch('os.makedirs')
def test_render_project_templates(mock_makedirs, mock_open_file):
    details = {'frontend': 'React', 'backend': 'Django', 'database': 'PostgreSQL'}
    renderer.render_project_templates(details)

    mock_makedirs.assert_called()
    mock_open_file.assert_called()
