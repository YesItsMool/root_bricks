# tests/test_env_setup.py
import subprocess
import unittest
from unittest.mock import patch, MagicMock, call
from root_bricks.utils.env_setup import (
    setup_environment, 
    create_virtual_env, 
    activate_virtual_env, 
    setup_database, 
    setup_frontend, 
    setup_backend, 
    check_docker_installed, 
    create_dockerfile,
    EnvironmentSetupError
)

class TestEnvSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_create_virtual_env(self, mock_subprocess):
        import platform
        create_virtual_env('test_env')
        py = 'python' if platform.system() == 'Windows' else 'python3'
        mock_subprocess.assert_called_once_with([py, '-m', 'venv', 'test_env'], check=True)

    @patch('subprocess.run')
    def test_activate_virtual_env(self, mock_subprocess):
        import os
        import platform
        activate_virtual_env('test_env')
        if platform.system() == 'Windows':
            expected_call = call(os.path.join('test_env', 'Scripts', 'activate'), shell=True, check=True, executable=None)
        else:
            expected_call = call(f"source {os.path.join('test_env', 'bin', 'activate')}", shell=True, check=True, executable='/bin/bash')
        self.assertIn(expected_call, mock_subprocess.call_args_list)

    @patch('root_bricks.utils.env_setup.postgresql.setup')
    def test_setup_database_postgresql(self, mock_postgresql_setup):
        details = {'database': 'PostgreSQL'}
        setup_database(details)
        mock_postgresql_setup.assert_called_once_with(details)

    @patch('root_bricks.utils.env_setup.react.setup')
    def test_setup_frontend_react(self, mock_react_setup):
        details = {'project_name': 'myapp'}
        setup_frontend('React', details)
        mock_react_setup.assert_called_once_with(details)

    @patch('root_bricks.utils.env_setup.django.setup')
    def test_setup_backend_django(self, mock_django_setup):
        details = {'project_name': 'myapp'}
        setup_backend('Django', details)
        mock_django_setup.assert_called_once_with(details)

    @patch('subprocess.run')
    def test_check_docker_installed(self, mock_subprocess):
        check_docker_installed()
        mock_subprocess.assert_called_once_with(['docker', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    @patch('root_bricks.utils.env_setup.setup_frontend_docker', return_value='FROM node:14-alpine\n')
    @patch('root_bricks.utils.env_setup.setup_backend_docker', return_value='FROM python:3.10-slim\n')
    def test_create_dockerfile(self, mock_setup_backend_docker, mock_setup_frontend_docker):
        import os
        import tempfile
        from pathlib import Path

        details = {
            'frontend': 'React',
            'backend': 'Django'
        }
        prev = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            try:
                os.chdir(tmp)
                create_dockerfile(details)
            finally:
                os.chdir(prev)
            content = (Path(tmp) / 'Dockerfile').read_text(encoding='utf-8')
        assert content == (
            'FROM python:3.10-slim\n'
            'FROM node:14-alpine\n'
            'FROM python:3.10-slim\n'
        )
        mock_setup_frontend_docker.assert_called_once_with('React')
        mock_setup_backend_docker.assert_called_once_with('Django')

    @patch('root_bricks.utils.env_setup.create_virtual_env')
    @patch('root_bricks.utils.env_setup.activate_virtual_env')
    @patch('root_bricks.utils.env_setup.setup_database')
    @patch('root_bricks.utils.env_setup.setup_frontend')
    @patch('root_bricks.utils.env_setup.setup_backend')
    @patch('root_bricks.utils.env_setup.check_docker_installed')
    @patch('root_bricks.utils.env_setup.create_dockerfile')
    def test_setup_environment_success(self, mock_create_dockerfile, mock_check_docker, mock_setup_backend, mock_setup_frontend, mock_setup_database, mock_activate_env, mock_create_env):
        import os
        details = {
            'project_name': 'myapp',
            'frontend': 'React',
            'backend': 'Django',
            'database': 'PostgreSQL',
            'environment': 'development'
        }
        setup_environment(details)
        env_path = os.path.join('myapp', '.venv')
        mock_create_env.assert_called_once_with(env_path)
        mock_activate_env.assert_called_once_with(env_path)
        mock_setup_database.assert_called_once_with(details)
        mock_setup_frontend.assert_called_once_with('React', details)
        mock_setup_backend.assert_called_once_with('Django', details)
        mock_check_docker.assert_called_once()
        mock_create_dockerfile.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_create_virtual_env_failure(self, mock_subprocess):
        with self.assertRaises(EnvironmentSetupError):
            create_virtual_env('test_env')

if __name__ == '__main__':
    unittest.main()
