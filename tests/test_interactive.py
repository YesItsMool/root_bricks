# tests/test_interactive.py

import unittest
from unittest.mock import patch, MagicMock
from root_bricks.cli.interactive import interactive_setup, _get_user_input, _get_user_choice

class TestInteractiveSetup(unittest.TestCase):

    @patch('builtins.input', side_effect=['MyProject', '1', '1', '1', '1'])
    @patch('root_bricks.cli.interactive.generate_project')
    def test_interactive_setup_success(self, mock_generate_project, mock_input):
        interactive_setup()
        mock_generate_project.assert_called_once_with({
            'project_name': 'MyProject',
            'frontend': 'React',
            'backend': 'Django',
            'database': 'PostgreSQL',
            'debug': True,
            'environment': 'development',
            'backend_language': 'python',
            'database_name': 'default_db',
            'database_user': 'default_user',
            'database_password': 'default_pass',
            'database_host': 'localhost',
            'database_port': '5432'
        })

    @patch('builtins.input', side_effect=['', 'MyProject'])
    def test_get_user_input_non_empty(self, mock_input):
        result = _get_user_input("Enter the project name: ", str, non_empty=True)
        self.assertEqual(result, 'MyProject')

    @patch('builtins.input', side_effect=['invalid', '1'])
    def test_get_user_choice_invalid_selection(self, mock_input):
        choices = ['React', 'Angular', 'Vue', 'Base']
        result = _get_user_choice("Frontend Options", choices)
        self.assertEqual(result, 'React')

    @patch('builtins.input', side_effect=['2'])
    def test_get_user_choice_valid_selection(self, mock_input):
        choices = ['React', 'Angular', 'Vue', 'Base']
        result = _get_user_choice("Frontend Options", choices)
        self.assertEqual(result, 'Angular')

    @patch('root_bricks.cli.interactive.generate_project', side_effect=Exception("Unexpected error"))
    @patch('builtins.input', side_effect=['MyProject', '1', '1', '1', '1'])
    def test_interactive_setup_unexpected_error(self, mock_input, mock_generate_project):
        with self.assertRaises(SystemExit) as cm:
            interactive_setup()
        self.assertEqual(cm.exception.code, 1)

if __name__ == '__main__':
    unittest.main()
