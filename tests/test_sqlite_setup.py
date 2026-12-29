# tests/test_sqlite_setup.py

import unittest
from unittest.mock import patch, mock_open
import os
from root_bricks.core.tech_stack.database.sqlite import (
    setup,
    _create_sqlite_database,
    docker_configuration,
    SQLiteSetupError
)

class TestSQLiteSetup(unittest.TestCase):

    @patch('os.path.exists', return_value=False)
    @patch('builtins.open', new_callable=mock_open)
    def test_create_sqlite_database(self, mock_file, mock_exists):
        _create_sqlite_database('test_database.sqlite3')
        mock_file.assert_called_once_with('test_database.sqlite3', 'w')
        mock_file().write.assert_not_called()  # Ensure file is just created, not written to

    @patch('os.path.exists', return_value=True)
    @patch('root_bricks.core.tech_stack.database.sqlite._create_sqlite_database')
    def test_setup_existing_database(self, mock_create_db, mock_exists):
        setup('existing_database.sqlite3')
        # setup delegates; _create_sqlite_database itself skips existing files
        mock_create_db.assert_called_once_with('existing_database.sqlite3')

    @patch('os.path.exists', return_value=False)
    @patch('root_bricks.core.tech_stack.database.sqlite._create_sqlite_database')
    def test_setup_new_database(self, mock_create_db, mock_exists):
        setup('new_database.sqlite3')
        mock_create_db.assert_called_once_with('new_database.sqlite3')

    @patch('builtins.open', side_effect=OSError("Test error"))
    def test_create_sqlite_database_failure(self, mock_file):
        with self.assertRaises(SQLiteSetupError):
            _create_sqlite_database('test_database.sqlite3')

    def test_docker_configuration(self):
        dockerfile_content = docker_configuration('test_database.sqlite3')
        self.assertIn('COPY test_database.sqlite3 /app/test_database.sqlite3', dockerfile_content)
        self.assertIn('EXPOSE 8000', dockerfile_content)

if __name__ == '__main__':
    unittest.main()
