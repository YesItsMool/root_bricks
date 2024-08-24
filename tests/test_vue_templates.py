import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestVueTemplates(unittest.TestCase):

    def setUp(self):
        # Setup Jinja2 environment with the correct path to the templates
        template_dir = os.path.abspath('src/root_bricks/templates/frontend/vue')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_templates(self):
        templates = [
            ('index.html.j2', 'index.html'),
            ('main.js.j2', 'main.js'),
            ('App.vue.j2', 'App.vue'),
            ('router.js.j2', 'router.js'),
            ('store.js.j2', 'store.js'),
            ('vue.config.js.j2', 'vue.config.js'),
            ('package.json.j2', 'package.json')
        ]

        context = {
            'index.html.j2': {
                'project_name': 'MyVueApp'
            },
            'main.js.j2': {},
            'App.vue.j2': {},
            'router.js.j2': {
                'additional_routes': ['About', 'Contact']
            },
            'store.js.j2': {},
            'vue.config.js.j2': {},
            'package.json.j2': {
                'project_name': 'MyVueApp'
            }
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
                rendered_content = template.render(context.get(template_name, {}))

                # Assertions for content rendering
                if template_name == 'index.html.j2':
                    self.assertIn("<title>MyVueApp</title>", rendered_content)
                if template_name == 'router.js.j2':
                    self.assertIn("path: '/About'", rendered_content)
                    self.assertIn("path: '/Contact'", rendered_content)

            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('index.html.j2', 'index.html'),
            ('main.js.j2', 'main.js'),
            ('App.vue.j2', 'App.vue'),
            ('router.js.j2', 'router.js'),
            ('store.js.j2', 'store.js'),
            ('vue.config.js.j2', 'vue.config.js'),
            ('package.json.j2', 'package.json')
        ]

        context = {
            'index.html.j2': {
                'project_name': 'MyVueApp'
            },
            'main.js.j2': {},
            'App.vue.j2': {},
            'router.js.j2': {
                'additional_routes': ['About', 'Contact']
            },
            'store.js.j2': {},
            'vue.config.js.j2': {},
            'package.json.j2': {
                'project_name': 'MyVueApp'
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
