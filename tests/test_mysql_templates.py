import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestMySQLTemplates(unittest.TestCase):

    def setUp(self):
        # Setup Jinja2 environment with the correct path to the templates
        template_dir = os.path.abspath('src/root_bricks/templates/database/mysql')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_mysql_config_js_template(self):
        template_name = 'mysql-config.js.j2'
        context = {
            'mysql_host': 'localhost',
            'mysql_user': 'root',
            'mysql_password': 'password',
            'mysql_database': 'mydb'
        }

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render(context)

            # Assertions for content rendering
            self.assertIn("host: 'localhost'", rendered_content)
            self.assertIn("user: 'root'", rendered_content)
            self.assertIn("password: 'password'", rendered_content)
            self.assertIn("database: 'mydb'", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    def test_render_mysql_init_js_template(self):
        template_name = 'mysql-init.js.j2'

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render()

            # Assertions for content rendering
            self.assertIn("CREATE TABLE IF NOT EXISTS SampleTable", rendered_content)
            self.assertIn("INSERT INTO SampleTable (name)", rendered_content)
            self.assertIn("VALUES (?)", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('mysql-config.js.j2', 'mysql-config.js'),
            ('mysql-init.js.j2', 'mysql-init.js')
        ]

        context = {
            'mysql-config.js.j2': {
                'mysql_host': 'localhost',
                'mysql_user': 'root',
                'mysql_password': 'password',
                'mysql_database': 'mydb'
            },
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
