# tests/test_base_setup.py

import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
from src.root_bricks.core.tech_stack.frontend.base import (
    setup,
    _create_base_project,
    _render_base_templates,
    _create_docker_configuration,
    BaseSetupError
)

class TestBaseSetup(unittest.TestCase):

    @patch('os.makedirs')
    def test_create_base_project(self, mock_makedirs):
        _create_base_project('mybaseapp')
        mock_makedirs.assert_any_call('mybaseapp/css', exist_ok=True)
        mock_makedirs.assert_any_call('mybaseapp/js', exist_ok=True)

    @patch('src.root_bricks.core.tech_stack.frontend.base.render_template')
    @patch('src.root_bricks.core.tech_stack.frontend.base._get_jinja_env')
    def test_render_base_templates(self, mock_get_env, mock_render_template):
        details = {
            'project_name': 'mybaseapp',
            'environment': 'development'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_base_templates(details)

        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/base/index.html.j2',
            context=details,
            output_path='mybaseapp/index.html'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/base/css/styles.css.j2',
            context=details,
            output_path='mybaseapp/css/styles.css'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/base/js/scripts.js.j2',
            context=details,
            output_path='mybaseapp/js/scripts.js'
        )

    @patch('builtins.open', new_callable=mock_open)
    def test_create_docker_configuration(self, mock_file):
        details = {
            'project_name': 'mybaseapp',
            'environment': 'development'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_file.assert_any_call('mybaseapp/Dockerfile', 'w')
        mock_file.assert_any_call('mybaseapp/docker-compose.yml', 'w')

        # Ensure that content was written to both files
        mock_file().write.assert_called()

    @patch('src.root_bricks.core.tech_stack.frontend.base._create_base_project')
    @patch('src.root_bricks.core.tech_stack.frontend.base._render_base_templates')
    @patch('src.root_bricks.core.tech_stack.frontend.base._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create):
        details = {
            'project_name': 'mybaseapp',
            'environment': 'development'
        }
        setup(details)
        mock_create.assert_called_once_with('mybaseapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('os.makedirs', side_effect=OSError("Test error"))
    def test_create_base_project_failure(self, mock_makedirs):
        with self.assertRaises(BaseSetupError):
            _create_base_project('mybaseapp')

if __name__ == '__main__':
    unittest.main()
