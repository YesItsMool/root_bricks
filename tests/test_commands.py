# tests/test_commands.py

import unittest
from unittest.mock import patch, MagicMock
import sys
from src.root_bricks.cli.commands import main

class TestCommands(unittest.TestCase):

    @patch('src.root_bricks.cli.commands.generate_project')
    def test_main_success(self, mock_generate_project):
        test_args = ['commands.py', '--project_name', 'MyProject', '--frontend', 'React', '--backend', 'Django', '--database', 'PostgreSQL', '--environment', 'production']
        with patch.object(sys, 'argv', test_args):
            main()
            mock_generate_project.assert_called_once_with({
                'project_name': 'MyProject',
                'frontend': 'React',
                'backend': 'Django',
                'database': 'PostgreSQL',
                'environment': 'production'
            })

    @patch('src.root_bricks.cli.commands.generate_project', side_effect=Exception("Unexpected error"))
    def test_main_unexpected_error(self, mock_generate_project):
        test_args = ['commands.py', '--project_name', 'MyProject', '--frontend', 'React', '--backend', 'Django', '--database', 'PostgreSQL', '--environment', 'production']
        with patch.object(sys, 'argv', test_args):
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 1)

    def test_missing_required_arguments(self):
        test_args = ['commands.py', '--project_name', 'MyProject', '--frontend', 'React', '--backend', 'Django']
        with patch.object(sys, 'argv', test_args):
            with self.assertRaises(SystemExit) as cm:
                main()
            self.assertEqual(cm.exception.code, 2)  # ArgumentParser exits with code 2 on error

if __name__ == '__main__':
    unittest.main()
