# tests/test_angular_setup.py

import unittest
from unittest.mock import patch, MagicMock, mock_open
import subprocess
from src.root_bricks.core.tech_stack.frontend.angular import (
    setup,
    _check_required_tools,
    _create_angular_project,
    _render_angular_templates,
    _create_docker_configuration,
    AngularSetupError
)

class TestAngularSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_required_tools(self, mock_subprocess):
        _check_required_tools()
        mock_subprocess.assert_any_call(['node', '--version'], check=True)
        mock_subprocess.assert_any_call(['npm', '--version'], check=True)

    @patch('subprocess.run')
    def test_create_angular_project(self, mock_subprocess):
        _create_angular_project('myangularapp')
        mock_subprocess.assert_called_once_with(['npx', '@angular/cli', 'new', 'myangularapp', '--skip-install'], check=True)

    @patch('src.root_bricks.core.tech_stack.frontend.angular.render_template')
    @patch('src.root_bricks.core.tech_stack.frontend.angular._get_jinja_env')
    def test_render_angular_templates(self, mock_get_env, mock_render_template):
        details = {
            'project_name': 'myangularapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_angular_templates(details)

        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/angular/angular.json.j2',
            context=details,
            output_path='myangularapp/angular.json'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/angular/src/index.html.j2',
            context=details,
            output_path='myangularapp/src/index.html'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/angular/src/styles.css.j2',
            context=details,
            output_path='myangularapp/src/styles.css'
        )

    @patch('builtins.open', new_callable=mock_open)
    def test_create_docker_configuration(self, mock_file):
        details = {
            'project_name': 'myangularapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_file.assert_any_call('myangularapp/Dockerfile', 'w')
        mock_file.assert_any_call('myangularapp/docker-compose.yml', 'w')

        # Ensure that content was written to both files
        mock_file().write.assert_called()

    @patch('src.root_bricks.core.tech_stack.frontend.angular._check_required_tools')
    @patch('src.root_bricks.core.tech_stack.frontend.angular._create_angular_project')
    @patch('src.root_bricks.core.tech_stack.frontend.angular._render_angular_templates')
    @patch('src.root_bricks.core.tech_stack.frontend.angular._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create, mock_check_tools):
        details = {
            'project_name': 'myangularapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        setup(details)
        mock_check_tools.assert_called_once()
        mock_create.assert_called_once_with('myangularapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_required_tools_failure(self, mock_subprocess):
        with self.assertRaises(AngularSetupError):
            _check_required_tools()

if __name__ == '__main__':
    unittest.main()
