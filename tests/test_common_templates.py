import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestCommonTemplates(unittest.TestCase):

    def setUp(self):
        # Setup Jinja2 environment with the correct path to the templates
        template_dir = os.path.abspath('src/root_bricks/templates/common')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_gitignore_template(self):
        template_name = '.gitignore.j2'

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render(frontend='React', backend='Django')

            # Assertions for content rendering
            self.assertIn("node_modules/", rendered_content)
            self.assertIn("env/", rendered_content)
            self.assertIn(".env", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    def test_render_readme_template(self):
        template_name = 'README.md.j2'
        context = {
            'project_name': 'MyApp',
            'project_description': 'A sample project description.',
            'repository_url': 'https://github.com/username/repo',
            'frontend': 'React',
            'backend': 'Django'
        }

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render(context)

            # Assertions for content rendering
            self.assertIn("# MyApp", rendered_content)
            self.assertIn("A sample project description.", rendered_content)
            self.assertIn("## Installation", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    def test_render_env_template(self):
        template_name = '.env.j2'
        context = {
            'secret_key': 'supersecretkey',
            'debug': True,
            'allowed_hosts': ['localhost', '127.0.0.1'],
            'database_url': 'postgres://user:password@localhost:5432/mydb',
            'api_base_url': 'http://localhost:8000/api',
            'additional_env_vars': {'LOG_LEVEL': 'debug'}
        }

        try:
            template = self.env.get_template(template_name)
            rendered_content = template.render(context)

            # Assertions for content rendering
            self.assertIn("SECRET_KEY=supersecretkey", rendered_content)
            self.assertIn("DEBUG=True", rendered_content)
            self.assertIn("ALLOWED_HOSTS=localhost,127.0.0.1", rendered_content)
            self.assertIn("DATABASE_URL=postgres://user:password@localhost:5432/mydb", rendered_content)
            self.assertIn("API_BASE_URL=http://localhost:8000/api", rendered_content)
            self.assertIn("LOG_LEVEL=debug", rendered_content)

        except TemplateNotFound:
            self.fail(f"Template '{template_name}' not found in the expected directory.")

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('.gitignore.j2', '.gitignore'),
            ('README.md.j2', 'README.md'),
            ('.env.j2', '.env'),
            ('LICENSE.j2', 'LICENSE'),
            ('Dockerfile.j2', 'Dockerfile'),
            ('docker-compose.yml.j2', 'docker-compose.yml'),
            ('Makefile.j2', 'Makefile'),
        ]

        context = {
            '.gitignore.j2': {'frontend': 'React', 'backend': 'Django'},
            'README.md.j2': {
                'project_name': 'MyApp',
                'project_description': 'A sample project description.',
                'repository_url': 'https://github.com/username/repo',
                'frontend': 'React',
                'backend': 'Django',
            },
            '.env.j2': {
                'secret_key': 'supersecretkey',
                'debug': True,
                'allowed_hosts': ['localhost', '127.0.0.1'],
                'database_url': 'postgres://user:password@localhost:5432/mydb',
                'api_base_url': 'http://localhost:8000/api',
                'additional_env_vars': {'LOG_LEVEL': 'debug'}
            },
            'LICENSE.j2': {'author': 'John Doe', 'current_year': '2024'},
            'Dockerfile.j2': {'backend': 'Django', 'frontend': 'React', 'project_name': 'MyApp'},
            'docker-compose.yml.j2': {'database_name': 'mydb', 'database_user': 'user', 'database_password': 'password', 'project_name': 'MyApp'},
            'Makefile.j2': {'project_name': 'MyApp'},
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
