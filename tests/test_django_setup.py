# tests/test_django_setup.py

import unittest
import subprocess
from unittest.mock import patch, MagicMock
from src.root_bricks.core.tech_stack.backend.django import (
    setup,
    _install_django,
    _create_django_project,
    _apply_migrations,
    _render_django_templates,
    _create_docker_configuration,
    DjangoSetupError
)

class TestDjangoSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_install_django(self, mock_subprocess):
        _install_django()
        mock_subprocess.assert_called_once_with(['pip', 'install', 'django'], check=True)

    @patch('subprocess.run')
    def test_create_django_project(self, mock_subprocess):
        _create_django_project('myproject')
        mock_subprocess.assert_called_once_with(['django-admin', 'startproject', 'myproject'], check=True)

    @patch('os.chdir')
    @patch('subprocess.run')
    def test_apply_migrations(self, mock_subprocess, mock_chdir):
        _apply_migrations('myproject')
        mock_chdir.assert_any_call('myproject')
        mock_chdir.assert_any_call('..')
        mock_subprocess.assert_called_once_with(['python', 'manage.py', 'migrate'], check=True)

    @patch('src.root_bricks.core.tech_stack.backend.django.render_template')
    @patch('src.root_bricks.core.tech_stack.backend.django._get_jinja_env')
    def test_render_django_templates(self, mock_get_env, mock_render_template):
        details = {
            'project_name': 'myproject',
            'secret_key': 'supersecretkey',
            'debug': True,
            'allowed_hosts': ['localhost', '127.0.0.1']
        }
        mock_env = MagicMock()
        mock_get_env.return_value = mock_env

        _render_django_templates(details)

        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/django/settings.py.j2',
            context=details,
            output_path='myproject/settings.py'
        )
        mock_render_template.assert_any_call(
            env=mock_env,
            template_name='backend/django/urls.py.j2',
            context=details,
            output_path='myproject/urls.py'
        )

    @patch('builtins.open', new_callable=MagicMock)
    def test_create_docker_configuration(self, mock_open):
        details = {
            'project_name': 'myproject',
            'debug': True,
            'database_name': 'mydatabase',
            'database_user': 'user',
            'database_password': 'password',
            'database_host': 'localhost',
            'database_port': '5432'
        }
        _create_docker_configuration(details)

        # Check that Dockerfile and docker-compose.yml were created
        mock_open.assert_any_call('Dockerfile', 'w')
        mock_open.assert_any_call('docker-compose.yml', 'w')

        # Ensure that content was written to both files
        dockerfile_handle = mock_open.return_value.__enter__.return_value
        dockerfile_handle.write.assert_called()

        docker_compose_handle = mock_open.return_value.__enter__.return_value
        docker_compose_handle.write.assert_called()

    @patch('src.root_bricks.core.tech_stack.backend.django._install_django')
    @patch('src.root_bricks.core.tech_stack.backend.django._create_django_project')
    @patch('src.root_bricks.core.tech_stack.backend.django._apply_migrations')
    @patch('src.root_bricks.core.tech_stack.backend.django._render_django_templates')
    @patch('src.root_bricks.core.tech_stack.backend.django._create_docker_configuration')
    def test_setup(self, mock_create_docker, mock_render, mock_migrate, mock_create, mock_install):
        details = {
            'project_name': 'myproject',
            'secret_key': 'supersecretkey',
            'debug': True,
            'allowed_hosts': ['localhost', '127.0.0.1'],
            'database_engine': 'django.db.backends.postgresql',
            'database_name': 'mydatabase',
            'database_user': 'user',
            'database_password': 'password',
            'database_host': 'localhost',
            'database_port': '5432'
        }
        setup(details)
        mock_install.assert_called_once()
        mock_create.assert_called_once_with('myproject')
        mock_migrate.assert_called_once_with('myproject')
        mock_render.assert_called_once_with(details)
        mock_create_docker.assert_called_once_with(details)

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_install_django_failure(self, mock_subprocess):
        with self.assertRaises(DjangoSetupError):
            _install_django()

if __name__ == '__main__':
    unittest.main()
