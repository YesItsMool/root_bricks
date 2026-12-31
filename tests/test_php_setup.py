# tests/test_php_setup.py

import unittest
from unittest.mock import patch, MagicMock, mock_open
import subprocess
from root_bricks.core.tech_stack.backend.php import (
    setup,
    _check_php_composer_installed,
    _create_php_project,
    _render_php_templates,
    _create_docker_configuration,
    PHPSetupError
)

class TestPHPSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_php_composer_installed(self, mock_subprocess):
        _check_php_composer_installed()
        mock_subprocess.assert_any_call(['php', '--version'], check=True)
        mock_subprocess.assert_any_call(['composer', '--version'], check=True)

    @patch('os.makedirs', return_value=None)
    @patch('builtins.open', new_callable=mock_open)
    def test_create_php_project(self, mock_file, mock_makedirs):
        import os
        _create_php_project('myphpapp')
        mock_makedirs.assert_called_once_with('myphpapp', exist_ok=True)
        mock_file.assert_called_once_with(os.path.join('myphpapp', 'index.php'), 'w')
        mock_file().write.assert_called_once_with("<?php\n\necho 'Hello, World!';\n\n?>")

    @patch('root_bricks.core.tech_stack.backend.php.render_template')
    @patch('root_bricks.core.tech_stack.backend.php._get_jinja_env')
    def test_render_php_templates(self, mock_get_env, mock_render_template):
        import os
        details = {
            'project_name': 'myphpapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_php_templates(details)

        mock_render_template.assert_called_once_with(
            env=mock_env,
            template_name='backend/php/index.php.j2',
            context=details,
            output_path=os.path.join('myphpapp', 'index.php')
        )

    @patch('builtins.open', new_callable=mock_open)
    def test_create_docker_configuration(self, mock_file):
        import os
        details = {
            'project_name': 'myphpapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_file.assert_any_call(os.path.join('myphpapp', 'Dockerfile'), 'w')
        mock_file.assert_any_call(os.path.join('myphpapp', 'docker-compose.yml'), 'w')

        # Ensure that content was written to both files
        mock_file().write.assert_called()

    @patch('root_bricks.core.tech_stack.backend.php._check_php_composer_installed')
    @patch('root_bricks.core.tech_stack.backend.php._create_php_project')
    @patch('root_bricks.core.tech_stack.backend.php._render_php_templates')
    @patch('root_bricks.core.tech_stack.backend.php._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create, mock_check_php):
        details = {
            'project_name': 'myphpapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        setup(details)
        mock_check_php.assert_called_once()
        mock_create.assert_called_once_with('myphpapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_php_composer_installed_failure(self, mock_subprocess):
        with self.assertRaises(PHPSetupError):
            _check_php_composer_installed()

if __name__ == '__main__':
    unittest.main()
