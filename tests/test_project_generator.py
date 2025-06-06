# tests/test_project_generator.py

import unittest
from unittest.mock import patch, MagicMock
from src.root_bricks.core.project_generator import generate_project, ProjectGenerationError

class TestProjectGenerator(unittest.TestCase):

    @patch('src.root_bricks.core.project_generator.create_project_structure')
    @patch('src.root_bricks.core.project_generator.setup_environment')
    @patch('src.root_bricks.core.project_generator.render_project_templates')
    @patch('src.root_bricks.core.project_generator.link_frontend_backend')
    def test_generate_project_success(self, mock_link, mock_render, mock_setup, mock_create):
        details = {
            'project_name': 'MyPlatformIndependentProject',
            'frontend': 'React',
            'backend': 'Django',
            'database': 'PostgreSQL',
            'environment': 'production'
        }

        generate_project(details)

        mock_create.assert_called_once_with(details)
        mock_setup.assert_called_once_with(details)
        mock_render.assert_called_once_with(details)
        mock_link.assert_called_once_with(details['frontend'], details['backend'], details['project_name'])

    def test_generate_project_missing_details(self):
        details = {
            'project_name': '',
            'frontend': 'React',
            'backend': 'Django',
            'database': 'PostgreSQL',
            'environment': 'production'
        }

        with self.assertRaises(ProjectGenerationError) as context:
            generate_project(details)

        self.assertTrue('Project name cannot be empty.' in str(context.exception))

    @patch('src.root_bricks.core.project_generator.create_project_structure')
    def test_generate_project_unexpected_exception(self, mock_create):
        mock_create.side_effect = Exception("Unexpected error")
        
        details = {
            'project_name': 'MyPlatformIndependentProject',
            'frontend': 'React',
            'backend': 'Django',
            'database': 'PostgreSQL',
            'environment': 'production'
        }

        with self.assertRaises(Exception) as context:
            generate_project(details)

        self.assertTrue('Unexpected error' in str(context.exception))

if __name__ == '__main__':
    unittest.main()
