# tests/test_postgresql_setup.py

import unittest
from unittest.mock import patch, mock_open
import subprocess
from src.root_bricks.core.tech_stack.database.postgresql import (
    setup,
    _check_postgresql_installed,
    _create_postgresql_configuration,
    docker_configuration,
    PostgreSQLSetupError
)

class TestPostgreSQLSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_postgresql_installed(self, mock_subprocess):
        _check_postgresql_installed()
        mock_subprocess.assert_called_once_with(['psql', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    @patch('os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_create_postgresql_configuration(self, mock_file, mock_makedirs):
        _create_postgresql_configuration()
        mock_makedirs.assert_called_once_with('/etc/postgresql/conf.d', exist_ok=True)
        mock_file.assert_called_once_with('/etc/postgresql/conf.d/postgresql.conf', 'w')
        mock_file().write.assert_called()

    def test_docker_configuration(self):
        dockerfile_content = docker_configuration()
        self.assertIn('FROM postgres:latest', dockerfile_content)
        self.assertIn('EXPOSE 5432', dockerfile_content)

    @patch('src.root_bricks.core.tech_stack.database.postgresql._check_postgresql_installed')
    @patch('src.root_bricks.core.tech_stack.database.postgresql._create_postgresql_configuration')
    def test_setup(self, mock_create_config, mock_check_installed):
        setup()
        mock_check_installed.assert_called_once()
        mock_create_config.assert_called_once()

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_postgresql_installed_failure(self, mock_subprocess):
        with self.assertRaises(PostgreSQLSetupError):
            _check_postgresql_installed()

    @patch('os.makedirs', side_effect=OSError("Test error"))
    def test_create_postgresql_configuration_failure(self, mock_makedirs):
        with self.assertRaises(PostgreSQLSetupError):
            _create_postgresql_configuration()

if __name__ == '__main__':
    unittest.main()
