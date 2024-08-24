import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestFrontendTemplates(unittest.TestCase):

    def setUp(self):
        # Setup Jinja2 environment with the correct path to the templates
        template_dir = os.path.abspath('src/root_bricks/templates/frontend')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_config_js_template(self):
        templates = [
            ('config.js.j2', 'config.js')
        ]

        context = {
            'config.js.j2': {
                'frontend': 'React',
                'api_base_url': 'http://localhost:8000/api',
                'log_level': 'debug',
                'react_strict_mode': True,
            }
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
                rendered_content = template.render(context.get(template_name, {}))

                # Assertions for content rendering
                self.assertIn("apiBaseUrl: 'http://localhost:8000/api'", rendered_content)
                self.assertIn("reactStrictMode: true", rendered_content)
                self.assertIn("logLevel: 'debug'", rendered_content)

            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

    def test_render_index_html_template(self):
        templates = [
            ('index.html.j2', 'index.html')
        ]

        context = {
            'index.html.j2': {
                'project_name': 'MyApp',
                'frontend': 'React',
            }
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
                rendered_content = template.render(context.get(template_name, {}))

                # Assertions for content rendering
                self.assertIn("<title>MyApp - React Application</title>", rendered_content)
                self.assertIn("<script src=\"bundle.js\"></script>", rendered_content)
                self.assertIn("window.onerror", rendered_content)

            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('config.js.j2', 'config.js'),
            ('index.html.j2', 'index.html')
        ]

        context = {
            'config.js.j2': {
                'frontend': 'React',
                'api_base_url': 'http://localhost:8000/api',
                'log_level': 'debug',
                'react_strict_mode': True,
            },
            'index.html.j2': {
                'project_name': 'MyApp',
                'frontend': 'React',
            }
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
                rendered_content = template.render(context.get(template_name, {}))

                # Simulate writing to a file
                with open(output_file, 'w') as f:
                    f.write(rendered_content)

                # Verify the file was opened and written correctly
                mock_file.assert_called_with(output_file, 'w')
                mock_file().write.assert_called_with(rendered_content)

            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

if __name__ == '__main__':
    unittest.main()
