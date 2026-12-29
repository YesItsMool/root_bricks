import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound

class TestMasterTemplate(unittest.TestCase):

    def setUp(self):
        template_dir = 'src/root_bricks/templates/'
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_master_template_mongodb_js(self):
        context = {
            'backend_language': 'javascript',
            'database': 'mongodb',
            'mongo_uri': 'mongodb://localhost:27017/mydb'
        }
        try:
            template = self.env.get_template('master_template.j2')
            rendered_content = template.render(context).strip()
            print(rendered_content)

            # Adjust the regex pattern to correctly match the rendered content
            self.assertRegex(rendered_content, r"const mongoURI = 'mongodb://localhost:27017/mydb';\s+mongoose\.connect\(mongoURI,\s*\{")

        except TemplateNotFound:
            self.fail("Template 'master_template.j2' not found.")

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
        try:
            template = self.env.get_template('master_template.j2')
            rendered_content = template.render(context).strip()
            print(rendered_content)

            # Adjust the regex pattern to correctly match the rendered content
            self.assertIn('String URL = "jdbc:postgresql://localhost/mydb";', rendered_content)
            self.assertRegex(rendered_content, r'DriverManager\.getConnection\(URL,\s*USER,\s*PASSWORD\)')

        except TemplateNotFound:
            self.fail("Template 'master_template.j2' not found.")

    def test_master_template_sqlite_js(self):
        context = {
            'backend_language': 'javascript',
            'database': 'sqlite',
            'sqlite_database': 'mydb.sqlite'
        }
        try:
            template = self.env.get_template('master_template.j2')
            rendered_content = template.render(context).strip()
            print(rendered_content)

            # Adjust the regex pattern to correctly match the rendered content
            self.assertRegex(rendered_content, r"const dbPath = path\.resolve\(__dirname, 'mydb\.sqlite'\);\s+const db = new sqlite3\.Database\(dbPath,")

        except TemplateNotFound:
            self.fail("Template 'master_template.j2' not found.")


if __name__ == '__main__':
    unittest.main()
