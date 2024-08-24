# tests/test_react_templates.py

import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestReactTemplates(unittest.TestCase):

    def setUp(self):
        template_dir = os.path.abspath('src/root_bricks/templates/frontend/react')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_index_html_template(self):
        try:
            template = self.env.get_template('index.html.j2')
        except TemplateNotFound:
            self.fail("Template 'index.html.j2' not found in the expected directory.")

        context = {
            'project_name': 'MyReactApp'
        }
        rendered_content = template.render(context)

        self.assertIn('<title>MyReactApp</title>', rendered_content)
        self.assertIn('<div id="root"></div>', rendered_content)

    def test_render_app_js_template(self):
        try:
            template = self.env.get_template('app.js.j2')
        except TemplateNotFound:
            self.fail("Template 'app.js.j2' not found in the expected directory.")

        context = {
            'project_name': 'MyReactApp',
            'project_description': 'This is a sample React project.'
        }
        rendered_content = template.render(context)

        self.assertIn('<h1>Welcome to MyReactApp</h1>', rendered_content)
        self.assertIn('<p>This is a sample React project.</p>', rendered_content)
        self.assertIn('console.log', rendered_content)
        self.assertIn('axios.get', rendered_content)

    def test_render_index_js_template(self):
        try:
            template = self.env.get_template('index.js.j2')
        except TemplateNotFound:
            self.fail("Template 'index.js.j2' not found in the expected directory.")

        rendered_content = template.render()

        self.assertIn("import App from './App';", rendered_content)
        self.assertIn("console.log('Starting React application...');", rendered_content)

    def test_render_package_json_template(self):
        try:
            template = self.env.get_template('package.json.j2')
        except TemplateNotFound:
            self.fail("Template 'package.json.j2' not found in the expected directory.")

        context = {
            'project_name': 'MyReactApp',
            'project_description': 'This is a sample React project.',
            'author': 'Jane Doe'
        }
        rendered_content = template.render(context)

        self.assertIn('"name": "MyReactApp"', rendered_content)
        self.assertIn('"description": "This is a sample React project."', rendered_content)
        self.assertIn('"author": "Jane Doe"', rendered_content)
        self.assertIn('"axios"', rendered_content)

    def test_render_app_test_js_template(self):
        try:
            template = self.env.get_template('App.test.js.j2')
        except TemplateNotFound:
            self.fail("Template 'App.test.js.j2' not found in the expected directory.")

        context = {
            'project_name': 'MyReactApp'
        }
        rendered_content = template.render(context)

        self.assertIn("import App from './App';", rendered_content)
        self.assertIn("Welcome to MyReactApp", rendered_content)

    def test_render_config_js_template(self):
        try:
            template = self.env.get_template('config.js.j2')
        except TemplateNotFound:
            self.fail("Template 'config.js.j2' not found in the expected directory.")

        context = {
            'secret_key': 'supersecretkey',
            'api_url': 'https://api.example.com'
        }
        rendered_content = template.render(context)

        self.assertIn("secretKey: 'supersecretkey'", rendered_content)
        self.assertIn("apiUrl: 'https://api.example.com'", rendered_content)

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('index.html.j2', 'index.html'),
            ('app.js.j2', 'app.js'),
            ('index.js.j2', 'index.js'),
            ('package.json.j2', 'package.json'),
            ('App.test.js.j2', 'App.test.js'),
            ('config.js.j2', 'config.js')
        ]

        context = {
            'index.html.j2': {
                'project_name': 'MyReactApp'
            },
            'app.js.j2': {
                'project_name': 'MyReactApp',
                'project_description': 'This is a sample React project.'
            },
            'index.js.j2': {},
            'package.json.j2': {
                'project_name': 'MyReactApp',
                'project_description': 'This is a sample React project.',
                'author': 'Jane Doe'
            },
            'App.test.js.j2': {
                'project_name': 'MyReactApp'
            },
            'config.js.j2': {
                'secret_key': 'supersecretkey',
                'api_url': 'https://api.example.com'
            }
        }

        for template_name, output_file in templates:
            try:
                template = self.env.get_template(template_name)
            except TemplateNotFound:
                self.fail(f"Template '{template_name}' not found in the expected directory.")

            rendered_content = template.render(context[template_name])

            with patch('builtins.open', mock_open()) as mock_file:
                with open(output_file, 'w') as f:
                    f.write(rendered_content)

                mock_file.assert_called_once_with(output_file, 'w')
                mock_file().write.assert_called_once_with(rendered_content)

if __name__ == '__main__':
    unittest.main()
