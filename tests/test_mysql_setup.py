# tests/test_mysql_setup.py

import unittest
from unittest.mock import patch, mock_open
import subprocess
from root_bricks.core.tech_stack.database.mysql import (
    setup,
    _check_mysql_installed,
    _create_mysql_configuration,
    docker_configuration,
    MySQLSetupError
)

class TestMySQLSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_mysql_installed(self, mock_subprocess):
        _check_mysql_installed()
        mock_subprocess.assert_called_once_with(['mysql', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    @patch('os.geteuid', return_value=0, create=True)
    @patch('os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_create_mysql_configuration(self, mock_file, mock_makedirs, mock_geteuid):
        details = {'project_name': 'myapp'}
        _create_mysql_configuration(details)
        mock_makedirs.assert_called_once_with('/etc/mysql/conf.d', exist_ok=True)
        mock_file.assert_called_once_with('/etc/mysql/conf.d/mysql.cnf', 'w')
        mock_file().write.assert_called()

    def test_docker_configuration(self):
        dockerfile_content = docker_configuration()
        self.assertIn('FROM mysql:latest', dockerfile_content)
        self.assertIn('EXPOSE 3306', dockerfile_content)

    @patch('root_bricks.core.tech_stack.database.mysql._check_mysql_installed')
    @patch('root_bricks.core.tech_stack.database.mysql._create_mysql_configuration')
    def test_setup(self, mock_create_config, mock_check_installed):
        setup()
        mock_check_installed.assert_called_once()
        mock_create_config.assert_called_once_with({'project_name': 'default'})

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_mysql_installed_failure(self, mock_subprocess):
        with self.assertRaises(MySQLSetupError):
            _check_mysql_installed()

    @patch('os.makedirs', side_effect=OSError("Test error"))
    def test_create_mysql_configuration_failure(self, mock_makedirs):
        with self.assertRaises(MySQLSetupError):
            _create_mysql_configuration({'project_name': 'myapp'})

if __name__ == '__main__':
    unittest.main()
