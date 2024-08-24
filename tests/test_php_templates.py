# tests/test_php_templates.py

import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestPHPTemplates(unittest.TestCase):

    def setUp(self):
        template_dir = os.path.abspath('src/root_bricks/templates/backend/php')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_index_php_template(self):
        try:
            template = self.env.get_template('index.php.j2')
        except TemplateNotFound:
            self.fail("Template 'index.php.j2' not found in the expected directory.")

        context = {
            'routes': ['users', 'products']
        }
        rendered_content = template.render(context)

        # Check that the routes were included correctly
        self.assertIn("require __DIR__ . '/routes/users.php';", rendered_content)
        self.assertIn("require __DIR__ . '/routes/products.php';", rendered_content)

    def test_render_routes_php_template(self):
        try:
            template = self.env.get_template('routes.php.j2')
        except TemplateNotFound:
            self.fail("Template 'routes.php.j2' not found in the expected directory.")

        context = {
            'routes': ['users', 'products']
        }
        rendered_content = template.render(context)

        # Check that the routes were defined correctly
        self.assertIn("$app->group('/users', function (RouteCollectorProxy $group) {", rendered_content)
        self.assertIn("$group->get('', function (Request $request, Response $response) {", rendered_content)
        self.assertIn("$app->group('/products', function (RouteCollectorProxy $group) {", rendered_content)

    def test_render_composer_json_template(self):
        try:
            template = self.env.get_template('composer.json.j2')
        except TemplateNotFound:
            self.fail("Template 'composer.json.j2' not found in the expected directory.")

        context = {
            'project_name': 'myphpapp',
            'project_description': 'A simple PHP application',
            'author': 'John Doe',
            'email': 'john.doe@example.com'
        }
        rendered_content = template.render(context)

        self.assertIn('"name": "myphpapp"', rendered_content)
        self.assertIn('"description": "A simple PHP application"', rendered_content)
        self.assertIn('"name": "John Doe"', rendered_content)

    def test_render_config_php_template(self):
        try:
            template = self.env.get_template('config.php.j2')
        except TemplateNotFound:
            self.fail("Template 'config.php.j2' not found in the expected directory.")

        context = {
            'display_error_details': True,
            'log_error_details': True,
            'log_errors': True,
            'db_host': 'localhost',
            'db_name': 'mydatabase',
            'db_user': 'root',
            'db_password': 'password'
        }
        rendered_content = template.render(context)

        self.assertIn("'driver' => 'mysql'", rendered_content)
        self.assertIn("'host' => 'localhost'", rendered_content)
        self.assertIn("'database' => 'mydatabase'", rendered_content)
        self.assertIn("'username' => 'root'", rendered_content)

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('index.php.j2', 'index.php'),
            ('routes.php.j2', 'routes.php'),
            ('composer.json.j2', 'composer.json'),
            ('config.php.j2', 'config.php'),
        ]

        context = {
            'index.php.j2': {
                'routes': ['users', 'products']
            },
            'routes.php.j2': {
                'routes': ['users', 'products']
            },
            'composer.json.j2': {
                'project_name': 'myphpapp',
                'project_description': 'A simple PHP application',
                'author': 'John Doe',
                'email': 'john.doe@example.com'
            },
            'config.php.j2': {
                'display_error_details': True,
                'log_error_details': True,
                'log_errors': True,
                'db_host': 'localhost',
                'db_name': 'mydatabase',
                'db_user': 'root',
                'db_password': 'password'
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
