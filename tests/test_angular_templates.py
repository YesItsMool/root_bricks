import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestAngularTemplates(unittest.TestCase):

    def setUp(self):
        # Setup Jinja2 environment with the correct path to the templates
        template_dir = os.path.abspath('src/root_bricks/templates/frontend/angular')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_templates(self):
        templates = [
            ('index.html.j2', 'index.html'),
            ('app.module.ts.j2', 'app.module.ts'),
            ('app.component.ts.j2', 'app.component.ts'),
            ('app.component.html.j2', 'app.component.html'),
            ('app.component.css.j2', 'app.component.css'),
            ('angular.json.j2', 'angular.json'),
            ('package.json.j2', 'package.json')
        ]

        context = {
            'index.html.j2': {
                'project_name': 'MyAngularApp'
            },
            'app.module.ts.j2': {
                'additional_components': ['MyComponent'],
                'additional_modules': ['MyModule']
            },
            'app.component.ts.j2': {
                'project_name': 'MyAngularApp'
            },
            'app.component.html.j2': {
                'project_name': 'MyAngularApp'
            },
            'app.component.css.j2': {},
            'angular.json.j2': {
                'project_name': 'MyAngularApp'
            },
            'package.json.j2': {
                'project_name': 'MyAngularApp'
            }
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
                rendered_content = template.render(context.get(template_name, {}))

                # Assertions for content rendering
                if template_name == 'index.html.j2':
                    self.assertIn("<title>MyAngularApp</title>", rendered_content)
                if template_name == 'app.module.ts.j2':
                    self.assertIn("MyComponent", rendered_content)
                    self.assertIn("MyModule", rendered_content)
                if template_name == 'app.component.ts.j2':
                    self.assertIn("title = 'MyAngularApp';", rendered_content)
                if template_name == 'angular.json.j2':
                    self.assertIn('"outputPath": "dist/MyAngularApp"', rendered_content)

            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('index.html.j2', 'index.html'),
            ('app.module.ts.j2', 'app.module.ts'),
            ('app.component.ts.j2', 'app.component.ts'),
            ('app.component.html.j2', 'app.component.html'),
            ('app.component.css.j2', 'app.component.css'),
            ('angular.json.j2', 'angular.json'),
            ('package.json.j2', 'package.json')
        ]

        context = {
            'index.html.j2': {
                'project_name': 'MyAngularApp'
            },
            'app.module.ts.j2': {
                'additional_components': ['MyComponent'],
                'additional_modules': ['MyModule']
            },
            'app.component.ts.j2': {
                'project_name': 'MyAngularApp'
            },
            'app.component.html.j2': {
                'project_name': 'MyAngularApp'
            },
            'app.component.css.j2': {},
            'angular.json.j2': {
                'project_name': 'MyAngularApp'
            },
            'package.json.j2': {
                'project_name': 'MyAngularApp'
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
