import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestSQLiteTemplates(unittest.TestCase):

    def setUp(self):
        # Setup Jinja2 environment with the correct path to the templates
        template_dir = os.path.abspath('src/root_bricks/templates/database/sqlite')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_sqlite_config_js_template(self):
        template_name = 'sqlite-config.js.j2'
        context = {
            'sqlite_database': 'mydatabase.sqlite'
        }

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render(context)

            # Assertions for content rendering
            self.assertIn("const dbPath = path.resolve(__dirname, 'mydatabase.sqlite');", rendered_content)
            self.assertIn("Connected to the SQLite database", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    def test_render_sqlite_init_sql_template(self):
        template_name = 'sqlite-init.sql.j2'

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render()

            # Assertions for content rendering
            self.assertIn("CREATE TABLE IF NOT EXISTS SampleTable", rendered_content)
            self.assertIn("INSERT INTO SampleTable (name) VALUES ('Default Entry')", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    def test_render_sqlite_seed_js_template(self):
        template_name = 'sqlite-seed.js.j2'

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render()

            # Assertions for content rendering
            self.assertIn("INSERT INTO SampleTable (name)", rendered_content)
            self.assertIn("Sample Data 1", rendered_content)
            self.assertIn("Sample Data 2", rendered_content)
            self.assertIn("Sample Data 3", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('sqlite-config.js.j2', 'sqlite-config.js'),
            ('sqlite-init.sql.j2', 'sqlite-init.sql'),
            ('sqlite-seed.js.j2', 'sqlite-seed.js')
        ]

        context = {
            'sqlite-config.js.j2': {
                'sqlite_database': 'mydatabase.sqlite'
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
