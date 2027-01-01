# tests/test_flask_setup.py

import unittest
import subprocess
from unittest.mock import patch, MagicMock
from root_bricks.core.tech_stack.backend.flask import (
    setup,
    _install_flask,
    _create_flask_project,
    _render_flask_templates,
    _create_docker_configuration,
    FlaskSetupError
)

class TestFlaskSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_install_flask(self, mock_subprocess):
        _install_flask()
        mock_subprocess.assert_called_once_with(['pip', 'install', 'flask'], check=True)

    @patch('os.makedirs', return_value=None)
    def test_create_flask_project(self, mock_makedirs):
        import os
        _create_flask_project('myflaskapp')
        mock_makedirs.assert_called_once_with(os.path.join('myflaskapp', 'backend', 'app'), exist_ok=True)

    @patch('root_bricks.core.tech_stack.backend.flask.render_template')
    @patch('root_bricks.core.tech_stack.backend.flask._get_jinja_env')
    def test_render_flask_templates(self, mock_get_env, mock_render_template):
        import os
        details = {
            'project_name': 'myflaskapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_flask_templates(details)

        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/flask/app.py.j2',
            context=details,
            output_path=os.path.join('myflaskapp', 'backend', 'app', 'app.py')
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/flask/config.py.j2',
            context=details,
            output_path=os.path.join('myflaskapp', 'backend', 'app', 'config.py')
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/flask/run.py.j2',
            context=details,
            output_path=os.path.join('myflaskapp', 'backend', 'run.py')
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/flask/requirements.txt.j2',
            context=details,
            output_path=os.path.join('myflaskapp', 'backend', 'requirements.txt')
        )

    @patch('builtins.open', new_callable=MagicMock)
    def test_create_docker_configuration(self, mock_open):
        details = {
            'project_name': 'myflaskapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_open.assert_any_call('myflaskapp/Dockerfile', 'w')
        mock_open.assert_any_call('myflaskapp/docker-compose.yml', 'w')

        # Ensure that content was written to both files
        dockerfile_handle = mock_open.return_value.__enter__.return_value
        dockerfile_handle.write.assert_called()

        docker_compose_handle = mock_open.return_value.__enter__.return_value
        docker_compose_handle.write.assert_called()

    @patch('root_bricks.core.tech_stack.backend.flask._install_flask')
    @patch('root_bricks.core.tech_stack.backend.flask._create_flask_project')
    @patch('root_bricks.core.tech_stack.backend.flask._render_flask_templates')
    @patch('root_bricks.core.tech_stack.backend.flask._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create, mock_install):
        details = {
            'project_name': 'myflaskapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        setup(details)
        mock_install.assert_called_once()
        mock_create.assert_called_once_with('myflaskapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_install_flask_failure(self, mock_subprocess):
        with self.assertRaises(FlaskSetupError):
            _install_flask()

if __name__ == '__main__':
    unittest.main()
