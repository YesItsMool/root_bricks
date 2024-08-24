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
            self.assertRegex(rendered_content, r"mongoose\.connect\('mongodb://localhost:27017/mydb',\s*\{")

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
            self.assertRegex(rendered_content, r'DriverManager\.getConnection\("jdbc:postgresql://localhost/mydb",\s*"postgres",\s*"password"\)')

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
            self.assertRegex(rendered_content, r"new sqlite3\.Database\(path\.resolve\(__dirname, 'mydb\.sqlite'\)\)")

        except TemplateNotFound:
            self.fail("Template 'master_template.j2' not found.")


if __name__ == '__main__':
    unittest.main()
