# tests/test_flask_templates.py

import unittest
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
from unittest.mock import patch, mock_open
import os

class TestFlaskTemplates(unittest.TestCase):

    def setUp(self):
        template_dir = os.path.abspath('src/root_bricks/templates/backend/flask')
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def test_render_app_py_template(self):
        try:
            template = self.env.get_template('app.py.j2')
        except TemplateNotFound:
            self.fail("Template 'app.py.j2' not found in the expected directory.")

        context = {
            'debug': True,
            'blueprints': ['auth', 'main']
        }
        rendered_content = template.render(context)

        # Check that the blueprints were rendered correctly
        self.assertIn("from auth import bp as auth_bp", rendered_content)
        self.assertIn("app.register_blueprint(auth_bp)", rendered_content)
        self.assertIn("from main import bp as main_bp", rendered_content)
        self.assertIn("app.register_blueprint(main_bp)", rendered_content)
        self.assertIn("app.run(debug=True)", rendered_content)

    def test_render_config_py_template(self):
        try:
            template = self.env.get_template('config.py.j2')
        except TemplateNotFound:
            self.fail("Template 'config.py.j2' not found in the expected directory.")

        context = {
            'secret_key': 'supersecretkey',
            'database_url': 'sqlite:///mydatabase.db',
            'debug': True,
            'environment': 'development',
            'testing': False
        }
        rendered_content = template.render(context)

        self.assertIn("SECRET_KEY = os.environ.get('SECRET_KEY') or 'supersecretkey'", rendered_content)
        self.assertIn("SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///mydatabase.db'", rendered_content)
        self.assertIn("DEBUG = True", rendered_content)
        self.assertIn("ENV = os.environ.get('FLASK_ENV') or 'development'", rendered_content)

    def test_render_requirements_txt_template(self):
        try:
            template = self.env.get_template('requirements.txt.j2')
        except TemplateNotFound:
            self.fail("Template 'requirements.txt.j2' not found in the expected directory.")

        context = {
            'use_migrate': True,
            'use_jwt': True
        }
        rendered_content = template.render(context)

        self.assertIn("Flask==2.1.0", rendered_content)
        self.assertIn("Flask-SQLAlchemy==2.5.1", rendered_content)
        self.assertIn("Flask-Migrate==3.1.0", rendered_content)
        self.assertIn("Flask-JWT-Extended==4.3.1", rendered_content)

    def test_render_run_py_template(self):
        try:
            template = self.env.get_template('run.py.j2')
        except TemplateNotFound:
            self.fail("Template 'run.py.j2' not found in the expected directory.")

        rendered_content = template.render()

        self.assertIn('app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))', rendered_content)

    @patch('builtins.open', new_callable=mock_open)
    def test_template_file_creation(self, mock_file):
        templates = [
            ('app.py.j2', 'app.py'),
            ('config.py.j2', 'config.py'),
            ('requirements.txt.j2', 'requirements.txt'),
            ('run.py.j2', 'run.py'),
        ]

        context = {
            'app.py.j2': {
                'debug': True,
                'blueprints': ['auth', 'main']
            },
            'config.py.j2': {
                'secret_key': 'supersecretkey',
                'database_url': 'sqlite:///mydatabase.db',
                'debug': True,
                'environment': 'development',
                'testing': False
            },
            'requirements.txt.j2': {
                'use_migrate': True,
                'use_jwt': True
            },
            'run.py.j2': {}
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
