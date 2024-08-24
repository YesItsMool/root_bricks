# tests/test_vue_setup.py

import unittest
from unittest.mock import patch, MagicMock, mock_open
import subprocess
from src.root_bricks.core.tech_stack.frontend.vue import (
    setup,
    _check_required_tools,
    _create_vue_project,
    _render_vue_templates,
    _create_docker_configuration,
    VueSetupError
)

class TestVueSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_required_tools(self, mock_subprocess):
        _check_required_tools()
        mock_subprocess.assert_any_call(['node', '--version'], check=True)
        mock_subprocess.assert_any_call(['npm', '--version'], check=True)

    @patch('subprocess.run')
    def test_create_vue_project(self, mock_subprocess):
        _create_vue_project('myvueapp')
        mock_subprocess.assert_called_once_with(['npx', '@vue/cli', 'create', 'myvueapp', '--default'], check=True)

    @patch('src.root_bricks.core.tech_stack.frontend.vue.render_template')
    @patch('src.root_bricks.core.tech_stack.frontend.vue._get_jinja_env')
    def test_render_vue_templates(self, mock_get_env, mock_render_template):
        details = {
            'project_name': 'myvueapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_vue_templates(details)

        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/vue/vue.config.js.j2',
            context=details,
            output_path='myvueapp/vue.config.js'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/vue/src/main.js.j2',
            context=details,
            output_path='myvueapp/src/main.js'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/vue/src/App.vue.j2',
            context=details,
            output_path='myvueapp/src/App.vue'
        )

    @patch('builtins.open', new_callable=mock_open)
    def test_create_docker_configuration(self, mock_file):
        details = {
            'project_name': 'myvueapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_file.assert_any_call('myvueapp/Dockerfile', 'w')
        mock_file.assert_any_call('myvueapp/docker-compose.yml', 'w')

        # Ensure that content was written to both files
        mock_file().write.assert_called()

    @patch('src.root_bricks.core.tech_stack.frontend.vue._check_required_tools')
    @patch('src.root_bricks.core.tech_stack.frontend.vue._create_vue_project')
    @patch('src.root_bricks.core.tech_stack.frontend.vue._render_vue_templates')
    @patch('src.root_bricks.core.tech_stack.frontend.vue._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create, mock_check_tools):
        details = {
            'project_name': 'myvueapp',
            'environment': 'development',
            'api_url': 'http://localhost:8000'
        }
        setup(details)
        mock_check_tools.assert_called_once()
        mock_create.assert_called_once_with('myvueapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_required_tools_failure(self, mock_subprocess):
        with self.assertRaises(VueSetupError):
            _check_required_tools()

if __name__ == '__main__':
    unittest.main()
