# tests/test_mongodb_setup.py

import unittest
from unittest.mock import patch, mock_open
import subprocess
from root_bricks.core.tech_stack.database.mongodb import (
    setup,
    _check_mongodb_installed,
    _create_mongodb_configuration,
    docker_configuration,
    MongoDBSetupError
)

class TestMongoDBSetup(unittest.TestCase):

    @patch('subprocess.run')
    def test_check_mongodb_installed(self, mock_subprocess):
        _check_mongodb_installed()
        mock_subprocess.assert_called_once_with(['mongod', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    @patch('os.geteuid', return_value=0, create=True)
    @patch('os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    def test_create_mongodb_configuration(self, mock_file, mock_makedirs, mock_geteuid):
        _create_mongodb_configuration({'project_name': 'myapp'})
        mock_makedirs.assert_called_once_with('/etc/mongod', exist_ok=True)
        mock_file.assert_called_once_with('/etc/mongod/mongod.conf', 'w')
        mock_file().write.assert_called()

    def test_docker_configuration(self):
        dockerfile_content = docker_configuration()
        self.assertIn('FROM mongo:latest', dockerfile_content)
        self.assertIn('EXPOSE 27017', dockerfile_content)

    @patch('root_bricks.core.tech_stack.database.mongodb._check_mongodb_installed')
    @patch('root_bricks.core.tech_stack.database.mongodb._create_mongodb_configuration')
    def test_setup(self, mock_create_config, mock_check_installed):
        setup()
        mock_check_installed.assert_called_once()
        mock_create_config.assert_called_once_with({'project_name': 'default'})

    @patch('subprocess.run', side_effect=subprocess.CalledProcessError(1, 'cmd'))
    def test_check_mongodb_installed_failure(self, mock_subprocess):
        with self.assertRaises(MongoDBSetupError):
            _check_mongodb_installed()

    @patch('os.makedirs', side_effect=OSError("Test error"))
    def test_create_mongodb_configuration_failure(self, mock_makedirs):
        with self.assertRaises(MongoDBSetupError):
            _create_mongodb_configuration({'project_name': 'myapp'})

if __name__ == '__main__':
    unittest.main()
