# tests/test_spring_setup.py

import unittest
from unittest.mock import patch, MagicMock, mock_open
import subprocess
from root_bricks.core.tech_stack.backend.spring import (
    setup,
    _check_required_tools,
    _create_spring_project,
    _render_spring_templates,
    _create_docker_configuration,
    SpringSetupError
)

class TestSpringSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_required_tools(self, mock_subprocess):
        _check_required_tools()
        mock_subprocess.assert_any_call(['curl', '--version'], check=True)
        mock_subprocess.assert_any_call(['java', '-version'], check=True)
        mock_subprocess.assert_any_call(['mvn', '-v'], check=True)

    @patch('zipfile.ZipFile')
    @patch('os.makedirs', return_value=None)
    @patch('subprocess.run')
    @patch('os.chdir')  # Mock os.chdir to prevent changing directories
    def test_create_spring_project(self, mock_chdir, mock_subprocess, mock_makedirs, mock_zipfile):
        _create_spring_project('myspringapp')
        mock_makedirs.assert_called_once_with('myspringapp', exist_ok=True)
        mock_subprocess.assert_any_call(['curl', '-G', 'https://start.spring.io/starter.zip', '-d', 'type=maven-project', '-d', 'language=java', '-d', 'bootVersion=3.0.0', '-d', 'baseDir=myspringapp', '-d', 'dependencies=web', '-o', 'myspringapp.zip'], check=True)
        mock_zipfile.assert_called_once_with('myspringapp.zip', 'r')
        mock_zipfile.return_value.__enter__.return_value.extractall.assert_called_once_with('.')
        mock_chdir.assert_called_once_with('myspringapp')

    @patch('root_bricks.core.tech_stack.backend.spring.render_template')
    @patch('root_bricks.core.tech_stack.backend.spring._get_jinja_env')
    def test_render_spring_templates(self, mock_get_env, mock_render_template):
        details = {
            'project_name': 'myspringapp',
            'environment': 'development',
            'database_url': 'jdbc:mysql://localhost:3306/mydatabase',
            'database_user': 'user',
            'database_password': 'password'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_spring_templates(details)

        mock_render_template.assert_called_once_with(
            env=mock_env,
            template_name='backend/spring/application.properties.j2',
            context=details,
            output_path='myspringapp/src/main/resources/application.properties'
        )

    @patch('builtins.open', new_callable=mock_open)
    def test_create_docker_configuration(self, mock_file):
        details = {
            'project_name': 'myspringapp',
            'environment': 'development',
            'database_url': 'jdbc:mysql://localhost:3306/mydatabase',
            'database_user': 'user',
            'database_password': 'password'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_file.assert_any_call('myspringapp/Dockerfile', 'w')
        mock_file.assert_any_call('myspringapp/docker-compose.yml', 'w')

        # Ensure that content was written to both files
        mock_file().write.assert_called()

    @patch('root_bricks.core.tech_stack.backend.spring._check_required_tools')
    @patch('root_bricks.core.tech_stack.backend.spring._create_spring_project')
    @patch('root_bricks.core.tech_stack.backend.spring._render_spring_templates')
    @patch('root_bricks.core.tech_stack.backend.spring._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create, mock_check_tools):
        details = {
            'project_name': 'myspringapp',
            'environment': 'development',
            'database_url': 'jdbc:mysql://localhost:3306/mydatabase',
            'database_user': 'user',
            'database_password': 'password'
        }
        setup(details)
        mock_check_tools.assert_called_once()
        mock_create.assert_called_once_with('myspringapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_required_tools_failure(self, mock_subprocess):
        with self.assertRaises(SpringSetupError):
            _check_required_tools()

if __name__ == '__main__':
    unittest.main()
