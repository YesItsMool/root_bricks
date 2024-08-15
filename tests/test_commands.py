import src.root_bricks.cli.commands as commands
from unittest.mock import patch

@patch('src.root_bricks.core.project_generator.generate_project')
def test_commands_main(mock_generate_project):
    with patch('sys.argv', ['commands.py', '--project_name', 'TestProject', '--frontend', 'React', '--backend', 'Django', '--database', 'PostgreSQL']):
        commands.main()

    mock_generate_project.assert_called_once_with({
        'project_name': 'TestProject',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'environment': 'development'
    })
