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
            const\s+mongoURI\s*=\s*['"]mongodb://localhost:27017/mydb['"];\s*
            mongoose\.connect\(mongoURI,\s*\{\s*
            useNewUrlParser:\s*true,\s*
            useUnifiedTopology:\s*true,?\s*
            \}\)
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
            String\s+URL\s*=\s*"jdbc:postgresql://localhost/mydb";.*?
            String\s+USER\s*=\s*"postgres";.*?
            String\s+PASSWORD\s*=\s*"password";.*?
            DriverManager\.getConnection\(URL,\s*USER,\s*PASSWORD\)
        """
        self.assertRegex(rendered_content, re.compile(expected_pattern, re.VERBOSE | re.DOTALL))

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
            const\s+dbPath\s*=\s*path\.resolve\(__dirname,\s*['"]mydb\.sqlite['"]\);\s*
            const\s+db\s*=\s*new\s+sqlite3\.Database\(dbPath,
        """
        self.assertRegex(rendered_content, re.compile(expected_pattern, re.VERBOSE))


if __name__ == '__main__':
    unittest.main()
