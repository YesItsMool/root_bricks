# tests/test_base_setup.py

import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
from root_bricks.core.tech_stack.frontend.base import (
    setup,
    _create_base_project,
    _render_base_templates,
    _create_docker_configuration,
    BaseSetupError
)

class TestBaseSetup(unittest.TestCase):

    @patch('os.makedirs')
    def test_create_base_project(self, mock_makedirs):
        _create_base_project({'project_name': 'mybaseapp', 'backend': 'Flask'})
        mock_makedirs.assert_any_call(os.path.join('mybaseapp', 'backend', 'app', 'templates'), exist_ok=True)
        mock_makedirs.assert_any_call(os.path.join('mybaseapp', 'backend', 'app', 'static', 'css'), exist_ok=True)
        mock_makedirs.assert_any_call(os.path.join('mybaseapp', 'backend', 'app', 'static', 'js'), exist_ok=True)

    @patch('root_bricks.core.tech_stack.frontend.base.render_template')
    @patch('root_bricks.core.tech_stack.frontend.base._get_jinja_env')
    def test_render_base_templates(self, mock_get_env, mock_render_template):
        details = {
            'project_name': 'mybaseapp',
            'backend': 'Flask',
            'environment': 'development'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_base_templates(details)

        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/base/base.html.j2',
            context=details,
            output_path=os.path.join('mybaseapp', 'backend', 'app', 'templates', 'index.html')
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/base/main.css.j2',
            context=details,
            output_path=os.path.join('mybaseapp', 'backend', 'app', 'static', 'css', 'styles.css')
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='frontend/base/main.js.j2',
            context=details,
            output_path=os.path.join('mybaseapp', 'backend', 'app', 'static', 'js', 'scripts.js')
        )

    @patch('builtins.open', new_callable=mock_open)
    def test_create_docker_configuration(self, mock_file):
        details = {
            'project_name': 'mybaseapp',
            'environment': 'development'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_file.assert_any_call(os.path.join('mybaseapp', 'Dockerfile'), 'w')
        mock_file.assert_any_call(os.path.join('mybaseapp', 'docker-compose.yml'), 'w')

        # Ensure that content was written to both files
        mock_file().write.assert_called()

    @patch('root_bricks.core.tech_stack.frontend.base._create_base_project')
    @patch('root_bricks.core.tech_stack.frontend.base._render_base_templates')
    @patch('root_bricks.core.tech_stack.frontend.base._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create):
        details = {
            'project_name': 'mybaseapp',
            'environment': 'development'
        }
        setup(details)
        mock_create.assert_called_once_with(details)
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('os.makedirs', side_effect=OSError("Test error"))
    def test_create_base_project_failure(self, mock_makedirs):
        with self.assertRaises(BaseSetupError):
            _create_base_project({'project_name': 'mybaseapp', 'backend': 'Flask'})

if __name__ == '__main__':
    unittest.main()
