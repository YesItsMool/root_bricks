import unittest
from jinja2 import Environment, FileSystemLoader
import re

class TestMasterTemplate(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Setup Jinja2 environment
        cls.env = Environment(loader=FileSystemLoader('src/root_bricks/templates'))

    def test_master_template_mongodb_js(self):
        context = {
            'backend_language': 'javascript',
            'database': 'mongodb',
            'mongo_uri': 'mongodb://localhost:27017/mydb'
        }
        template = self.env.get_template('master_template.j2')
        rendered_content = template.render(context).strip()
        print(rendered_content)  # Debugging the rendered content

        # Updated regex pattern to match the specific rendered content
        expected_pattern = r"""
            mongoose\.connect\(
                \s*['"]mongodb://localhost:27017/mydb['"]\s*,\s*\{\s*
                useNewUrlParser:\s*true,\s*
                useUnifiedTopology:\s*true\s*
            \}
        """
        self.assertRegex(rendered_content, re.compile(expected_pattern, re.VERBOSE))

    def test_master_template_postgresql_java(self):
        context = {
            'backend_language': 'java',
            'database': 'postgresql',
            'postgres_host': 'localhost',
            'postgres_user': 'postgres',
            'postgres_password': 'password',
            'postgres_database': 'mydb',
            'postgres_port': '5432'
        }
        template = self.env.get_template('master_template.j2')
        rendered_content = template.render(context).strip()
        print(rendered_content)  # Debugging the rendered content

        # Updated regex pattern to match the specific rendered content
        expected_pattern = r"""
            DriverManager\.getConnection\(
                \s*"jdbc:postgresql://localhost/mydb"\s*,\s*"postgres"\s*,\s*"password"\s*
            \)
        """
        self.assertRegex(rendered_content, re.compile(expected_pattern, re.VERBOSE))

    def test_master_template_sqlite_js(self):
        context = {
            'backend_language': 'javascript',
            'database': 'sqlite',
            'sqlite_database': 'mydb.sqlite'
        }
        template = self.env.get_template('master_template.j2')
        rendered_content = template.render(context).strip()
        print(rendered_content)  # Debugging the rendered content

        # Updated regex pattern to match the specific rendered content
        expected_pattern = r"""
            new\s+sqlite3\.Database\(
                path\.resolve\(
                    __dirname,\s*['"]mydb\.sqlite['"]
                \)
            \)
        """
        self.assertRegex(rendered_content, re.compile(expected_pattern, re.VERBOSE))


if __name__ == '__main__':
    unittest.main()
