# tests/test_express_setup.py
import subprocess
import unittest
from unittest.mock import patch, MagicMock
from src.root_bricks.core.tech_stack.backend.express import (
    setup,
    _check_node_npm_installed,
    _create_express_project,
    _render_express_templates,
    _create_docker_configuration,
    ExpressSetupError
)

class TestExpressSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_node_npm_installed(self, mock_subprocess):
        _check_node_npm_installed()
        mock_subprocess.assert_any_call(['node', '--version'], check=True)
        mock_subprocess.assert_any_call(['npm', '--version'], check=True)

    @patch('subprocess.run')
    @patch('os.makedirs', return_value=None)
    @patch('os.chdir')
    def test_create_express_project(self, mock_chdir, mock_makedirs, mock_subprocess):
        _create_express_project('myexpressapp')
        mock_makedirs.assert_called_once_with('myexpressapp', exist_ok=True)
        mock_chdir.assert_any_call('myexpressapp')
        mock_chdir.assert_any_call('..')
        mock_subprocess.assert_any_call(['npm', 'init', '-y'], check=True)
        mock_subprocess.assert_any_call(['npm', 'install', 'express'], check=True)

    @patch('src.root_bricks.core.tech_stack.backend.express.render_template')
    @patch('src.root_bricks.core.tech_stack.backend.express._get_jinja_env')
    def test_render_express_templates(self, mock_get_env, mock_render_template):
        details = {
            'project_name': 'myexpressapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_express_templates(details)

        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/express/app.js.j2',
            context=details,
            output_path='myexpressapp/app.js'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/express/config.js.j2',
            context=details,
            output_path='myexpressapp/config.js'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/express/routes.js.j2',
            context=details,
            output_path='myexpressapp/routes.js'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/express/package.json.j2',
            context=details,
            output_path='myexpressapp/package.json'
        )

    @patch('builtins.open', new_callable=MagicMock)
    def test_create_docker_configuration(self, mock_open):
        details = {
            'project_name': 'myexpressapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_open.assert_any_call('myexpressapp/Dockerfile', 'w')
        mock_open.assert_any_call('myexpressapp/docker-compose.yml', 'w')

        # Ensure that content was written to both files
        dockerfile_handle = mock_open.return_value.__enter__.return_value
        dockerfile_handle.write.assert_called()

        docker_compose_handle = mock_open.return_value.__enter__.return_value
        docker_compose_handle.write.assert_called()

    @patch('src.root_bricks.core.tech_stack.backend.express._check_node_npm_installed')
    @patch('src.root_bricks.core.tech_stack.backend.express._create_express_project')
    @patch('src.root_bricks.core.tech_stack.backend.express._render_express_templates')
    @patch('src.root_bricks.core.tech_stack.backend.express._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_create, mock_check_node):
        details = {
            'project_name': 'myexpressapp',
            'environment': 'development',
            'secret_key': 'supersecretkey'
        }
        setup(details)
        mock_check_node.assert_called_once()
        mock_create.assert_called_once_with('myexpressapp')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_node_npm_installed_failure(self, mock_subprocess):
        with self.assertRaises(ExpressSetupError):
            _check_node_npm_installed()

if __name__ == '__main__':
    unittest.main()
