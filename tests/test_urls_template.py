# tests/test_urls_template.py

import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open, call
import os

class TestUrlsTemplate(unittest.TestCase):

    def setUp(self):
        # Adjust the path according to your project structure
        template_dir = os.path.abspath('src/root_bricks/templates/backend/django')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_urls_template(self):
        # Ensure the template exists at the expected location
        try:
            template = self.env.get_template('urls.py.j2')
        except TemplateNotFound:
            self.fail("Template 'urls.py.j2' not found in the expected directory.")
        
        context = {
            'apps': ['myapp', 'anotherapp']
        }
        rendered_content = template.render(context)
        
        # Assertions to check that the context is rendered correctly
        self.assertIn("from django.contrib import admin", rendered_content)
        self.assertIn("from django.urls import path, include", rendered_content)
        self.assertIn("path('admin/', admin.site.urls)", rendered_content)
        self.assertIn("path('myapp/', include('myapp.urls'))", rendered_content)
        self.assertIn("path('anotherapp/', include('anotherapp.urls'))", rendered_content)

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        # Ensure the template exists at the expected location
        try:
            template = self.env.get_template('urls.py.j2')
        except TemplateNotFound:
            self.fail("Template 'urls.py.j2' not found in the expected directory.")
        
        context = {
            'apps': ['myapp', 'anotherapp']
        }
        rendered_content = template.render(context)
        
        # Simulate writing to a file
        with open('urls.py', 'w') as f:
            f.write(rendered_content)
        
        # Check if open was called correctly for writing the file
        mock_file.assert_has_calls([
            call('urls.py', 'w'),  # Called to write the rendered template
            call().__enter__(),
            call().write(rendered_content),
            call().__exit__(None, None, None)
        ])

if __name__ == '__main__':
    unittest.main()
