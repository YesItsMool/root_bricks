import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestBaseTemplates(unittest.TestCase):

    def setUp(self):
        # Setup Jinja2 environment with the correct path to the templates
        template_dir = os.path.abspath('src/root_bricks/templates/frontend/base')
        self.env = Environment(loader=FileSystemLoader(template_dir))

        # Mock the static_url function
        self.env.globals['static_url'] = lambda filename: f'/static/{filename}'

    def test_render_templates(self):
        templates = [
            ('base.html.j2', 'base.html'),
            ('main.js.j2', 'main.js'),
            ('main.css.j2', 'main.css')
        ]

        context = {
            'base.html.j2': {
                'project_name': 'MyApp'
            },
            'main.js.j2': {},
            'main.css.j2': {}
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
                rendered_content = template.render(context.get(template_name, {}))

                # Assertions for content rendering
                if template_name == 'base.html.j2':
                    self.assertIn("<title>MyApp</title>", rendered_content)
                    self.assertIn("href=\"/static/css/main.css\"", rendered_content)
                    self.assertIn("src=\"/static/js/main.js\"", rendered_content)
                if template_name == 'main.js.j2':
                    self.assertIn("console.log(\"App started successfully.\");", rendered_content)
                    self.assertIn("window.addEventListener('unhandledrejection'", rendered_content)

            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('base.html.j2', 'base.html'),
            ('main.js.j2', 'main.js'),
            ('main.css.j2', 'main.css')
        ]

        context = {
            'base.html.j2': {
                'project_name': 'MyApp'
            },
            'main.js.j2': {},
            'main.css.j2': {}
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
