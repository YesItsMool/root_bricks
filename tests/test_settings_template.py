# tests/test_settings_template.py

import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open, call
import os

class TestSettingsTemplate(unittest.TestCase):

    def setUp(self):
        # Adjust the path according to your project structure
        template_dir = os.path.abspath('src/root_bricks/templates/backend/django')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_settings_template(self):
        # Ensure the template exists at the expected location
        try:
            template = self.env.get_template('settings.py.j2')
        except TemplateNotFound:
            self.fail("Template 'settings.py.j2' not found in the expected directory.")
        
        context = {
            'secret_key': 'supersecretkey',
            'debug': True,
            'allowed_hosts': ['localhost', '127.0.0.1'],
            'third_party_apps': ['rest_framework', 'corsheaders'],
            'custom_apps': ['myapp', 'anotherapp'],
            'project_name': 'myproject',
            'database_engine': 'postgresql',
            'database_name': 'mydatabase',
            'database_user': 'myuser',
            'database_password': 'mypassword',
            'database_host': 'localhost',
            'database_port': '5432',
            'language_code': 'en-us',
            'time_zone': 'UTC'
        }
        rendered_content = template.render(context)
        
        # Assertions to check that the context is rendered correctly
        self.assertIn("SECRET_KEY = 'supersecretkey'", rendered_content)
        self.assertIn("DEBUG = True", rendered_content)
        # Update this assertion to account for double quotes
        self.assertIn('ALLOWED_HOSTS = ["localhost", "127.0.0.1"]', rendered_content)
        self.assertIn("'rest_framework'", rendered_content)
        self.assertIn("'myapp'", rendered_content)
        self.assertIn("'ENGINE': 'django.db.backends.postgresql'", rendered_content)
        self.assertIn("'NAME': 'mydatabase'", rendered_content)
        self.assertIn("'USER': 'myuser'", rendered_content)
        self.assertIn("'PASSWORD': 'mypassword'", rendered_content)
        self.assertIn("LANGUAGE_CODE = 'en-us'", rendered_content)
        self.assertIn("TIME_ZONE = 'UTC'", rendered_content)

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        # Ensure the template exists at the expected location
        try:
            template = self.env.get_template('settings.py.j2')
        except TemplateNotFound:
            self.fail("Template 'settings.py.j2' not found in the expected directory.")
        
        context = {
            'secret_key': 'supersecretkey',
            'debug': True,
            'allowed_hosts': ['localhost', '127.0.0.1'],
            'third_party_apps': ['rest_framework', 'corsheaders'],
            'custom_apps': ['myapp', 'anotherapp'],
            'project_name': 'myproject',
            'database_engine': 'postgresql',
            'database_name': 'mydatabase',
            'database_user': 'myuser',
            'database_password': 'mypassword',
            'database_host': 'localhost',
            'database_port': '5432',
            'language_code': 'en-us',
            'time_zone': 'UTC'
        }
        rendered_content = template.render(context)
        
        # Simulate writing to a file
        with open('settings.py', 'w') as f:
            f.write(rendered_content)
        
        # Check if open was called correctly for writing the file
        mock_file.assert_has_calls([
            call('settings.py', 'w'),  # Called to write the rendered template
            call().__enter__(),
            call().write(rendered_content),
            call().__exit__(None, None, None)
        ])

if __name__ == '__main__':
    unittest.main()
