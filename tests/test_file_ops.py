# tests/test_file_ops.py

import os
import unittest
from unittest.mock import patch, mock_open, call
from root_bricks.utils.file_ops import (
    create_project_structure,
    create_frontend_structure,
    create_backend_structure,
    create_database_structure,
    link_frontend_backend,
    safe_copy_file,
    safe_move_directory,
    delete_directory,
    FileOpsError
)

class TestFileOps(unittest.TestCase):

    @patch('shutil.rmtree')

    @patch('os.listdir', return_value=['dummy'])
    @patch('os.path.exists', return_value=True)
    @patch('os.makedirs')
    def test_create_frontend_structure_react(self, mock_makedirs, mock_exists, mock_listdir, mock_rmtree):
        create_frontend_structure('React', 'MyProject', 'Django')
        mock_rmtree.assert_called_once_with(os.path.join('MyProject', 'frontend'))
        mock_makedirs.assert_called_once_with(os.path.join('MyProject', 'frontend'))

    @patch('os.makedirs')
    def test_create_backend_structure_django(self, mock_makedirs):
        create_backend_structure('Django', 'MyProject')
        mock_makedirs.assert_any_call(os.path.join('MyProject', 'backend', 'templates'), exist_ok=True)
        mock_makedirs.assert_any_call(os.path.join('MyProject', 'backend', 'static'), exist_ok=True)

    @patch('os.makedirs')
    @patch('builtins.open', new_callable=mock_open)

    def test_create_database_structure_postgresql(self, mock_open, mock_makedirs):
        create_database_structure('PostgreSQL', 'MyProject')
        mock_open.assert_called_with(os.path.join('MyProject', 'backend', 'database_config.py'), 'w')
        mock_open().write.assert_called_with("# PostgreSQL configuration\n")

    @patch('root_bricks.utils.linking.react_linking.configure_proxy')
    @patch('root_bricks.utils.linking.react_linking.add_cors_settings')
    def test_link_frontend_backend_react_django(self, mock_cors, mock_proxy):
        link_frontend_backend('React', 'Django', 'MyProject')
        mock_cors.assert_called_once_with(
            os.path.join('MyProject', 'backend', 'settings.py'), 'django')
        mock_proxy.assert_called_once_with(
            'MyProject', 'react', 'http://localhost:8000')

    @patch('shutil.copy2')
    @patch('shutil.move')
    @patch('os.path.exists', return_value=True)
    def test_safe_copy_file_with_backup(self, mock_exists, mock_move, mock_copy):
        safe_copy_file('src_file', 'dest_file')
        mock_move.assert_called_with('dest_file', 'dest_file.backup')
        mock_copy.assert_called_with('src_file', 'dest_file')

    @patch('shutil.move')
    @patch('os.path.exists', return_value=True)
    def test_safe_move_directory_with_backup(self, mock_exists, mock_move):
        safe_move_directory('src_dir', 'dest_dir')
        mock_move.assert_any_call('dest_dir', 'dest_dir.backup')
        mock_move.assert_any_call('src_dir', 'dest_dir')

    @patch('shutil.rmtree')
    @patch('os.path.exists', return_value=True)
    def test_delete_directory(self, mock_exists, mock_rmtree):
        delete_directory('test_dir')
        mock_rmtree.assert_called_with('test_dir')

if __name__ == '__main__':
    unittest.main()
