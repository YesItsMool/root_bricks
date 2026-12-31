# tests/test_react_setup.py

import unittest
from unittest.mock import patch, MagicMock, mock_open
import subprocess
from root_bricks.core.tech_stack.frontend.react import (
    setup,
    _check_required_tools,
    _create_react_project,
    _render_react_templates,
    _create_docker_configuration,
    ReactSetupError
)

class TestReactSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_required_tools(self, mock_subprocess):
        _check_required_tools()
        mock_subprocess.assert_any_call(['node', '--version'], check=True)
        mock_subprocess.assert_any_call(['npm', '--version'], check=True)

    @patch('subprocess.run')
    def test_create_react_project(self, mock_subprocess):
        import os
        _create_react_project('myreactapp')
        mock_subprocess.assert_called_once_with(['npx', 'create-react-app', os.path.join('myreactapp', 'frontend')], check=True)

    @patch('root_bricks.core.tech_stack.frontend.react.render_template')
    @patch('root_bricks.core.tech_stack.frontend.react._get_jinja_env')
    def test_render_react_templates(self, mock_get_env, mock_render_template):
        import os
        details = {
            'project_name': 'myreactapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_react_templates(details)

        mock_render_template.assert_called_once_with(
            env=mock_env,
            template_name='frontend/react/config.js.j2',
            context=details,
            output_path=os.path.join('myreactapp', 'frontend', 'src', 'config.js')
        )

    @patch('builtins.open', new_callable=mock_open)
    def test_create_docker_configuration(self, mock_file):
        import os
        details = {
            'project_name': 'myreactapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile was created in frontend directory
        mock_file.assert_any_call(os.path.join('myreactapp', 'frontend', 'Dockerfile'), 'w')

        # Ensure that content was written to both files
        mock_file().write.assert_called()

    @patch('root_bricks.core.tech_stack.frontend.react._check_required_tools')
    @patch('root_bricks.core.tech_stack.frontend.react._create_react_project')
    @patch('root_bricks.core.tech_stack.frontend.react._render_react_templates')
    @patch('root_bricks.core.tech_stack.frontend.react._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create, mock_check_tools):
        details = {
            'project_name': 'myreactapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        setup(details)
        mock_check_tools.assert_called_once()
        mock_create.assert_called_once_with('myreactapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_required_tools_failure(self, mock_subprocess):
        with self.assertRaises(ReactSetupError):
            _check_required_tools()

if __name__ == '__main__':
    unittest.main()
