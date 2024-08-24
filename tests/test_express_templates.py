# tests/test_express_templates.py

import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestExpressTemplates(unittest.TestCase):

    def setUp(self):
        template_dir = os.path.abspath('src/root_bricks/templates/backend/express')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_app_js_template(self):
        try:
            template = self.env.get_template('app.js.j2')
        except TemplateNotFound:
            self.fail("Template 'app.js.j2' not found in the expected directory.")

        context = {
            'additional_routes': ['users', 'products']
        }
        rendered_content = template.render(context)

        # Check that the routes were rendered correctly
        self.assertIn("const users = require('./routes/users');", rendered_content)
        self.assertIn("const products = require('./routes/products');", rendered_content)
        self.assertIn("app.use('/users', users);", rendered_content)
        self.assertIn("app.use('/products', products);", rendered_content)

    def test_render_config_js_template(self):
        try:
            template = self.env.get_template('config.js.j2')
        except TemplateNotFound:
            self.fail("Template 'config.js.j2' not found in the expected directory.")

        context = {
            'secret_key': 'supersecretkey',
            'database_url': 'mongodb://localhost:27017/mydatabase'
        }
        rendered_content = template.render(context)

        self.assertIn("secretKey: 'supersecretkey'", rendered_content)
        self.assertIn("dbUrl: 'mongodb://localhost:27017/mydatabase'", rendered_content)
        self.assertIn("port: process.env.PORT || 3000", rendered_content)

    def test_render_package_json_template(self):
        try:
            template = self.env.get_template('package.json.j2')
        except TemplateNotFound:
            self.fail("Template 'package.json.j2' not found in the expected directory.")

        context = {
            'project_name': 'myexpressapp',
            'project_description': 'An Express.js project',
            'author': 'John Doe'
        }
        rendered_content = template.render(context)

        self.assertIn('"name": "myexpressapp"', rendered_content)
        self.assertIn('"description": "An Express.js project"', rendered_content)
        self.assertIn('"author": "John Doe"', rendered_content)
        self.assertIn('"express": "^4.17.1"', rendered_content)

    def test_render_routes_js_template(self):
        try:
            template = self.env.get_template('routes.js.j2')
        except TemplateNotFound:
            self.fail("Template 'routes.js.j2' not found in the expected directory.")

        rendered_content = template.render()

        self.assertIn("res.status(200).json({ message: 'API is working' });", rendered_content)

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('app.js.j2', 'app.js'),
            ('config.js.j2', 'config.js'),
            ('package.json.j2', 'package.json'),
            ('routes.js.j2', 'routes.js'),
        ]

        context = {
            'app.js.j2': {
                'additional_routes': ['users', 'products']
            },
            'config.js.j2': {
                'secret_key': 'supersecretkey',
                'database_url': 'mongodb://localhost:27017/mydatabase'
            },
            'package.json.j2': {
                'project_name': 'myexpressapp',
                'project_description': 'An Express.js project',
                'author': 'John Doe'
            },
            'routes.js.j2': {}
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
