# tests/test_template_renderer.py

import unittest
from unittest.mock import patch, MagicMock
from root_bricks.utils.template_renderer import (
    render_project_templates,
    render_template,
    render_frontend_templates,
    render_backend_templates,
    render_database_templates,
    TemplateRenderingError
)

class TestTemplateRenderer(unittest.TestCase):

    @patch('root_bricks.utils.template_renderer.Environment')
    @patch('root_bricks.utils.template_renderer.render_template')
    def test_render_project_templates(self, mock_render_template, mock_env):
        import os
        details = {
            'project_name': 'MyProject',
            'frontend': 'React',
            'backend': 'Django',
            'database': 'PostgreSQL'
        }
        mock_env.return_value = MagicMock()
        render_project_templates(details)
        
        # Assert common templates are rendered
        mock_render_template.assert_any_call(mock_env.return_value, 'common/README.md.j2', details, os.path.join('MyProject', 'README.md'))
        mock_render_template.assert_any_call(mock_env.return_value, 'common/.gitignore.j2', details, os.path.join('MyProject', '.gitignore'))
        
        # Assert frontend templates are rendered
        mock_render_template.assert_any_call(mock_env.return_value, 'frontend/react/config.js.j2', details, os.path.join('MyProject', 'frontend', 'src', 'config.js'))
        mock_render_template.assert_any_call(mock_env.return_value, 'frontend/react/index.html.j2', details, os.path.join('MyProject', 'frontend', 'public', 'index.html'))
        
        # Assert backend templates are rendered
        mock_render_template.assert_any_call(mock_env.return_value, 'backend/django/settings.py.j2', details, os.path.join('MyProject', 'backend', 'settings.py'))
        mock_render_template.assert_any_call(mock_env.return_value, 'backend/django/urls.py.j2', details, os.path.join('MyProject', 'backend', 'urls.py'))
        
        # Assert database templates are rendered (backend_language derived
        # from backend='Django' -> python)
        mock_render_template.assert_any_call(mock_env.return_value, 'database/postgresql/postgres-config.py.j2', details, os.path.join('MyProject', 'backend', 'postgres-config.py'))
        mock_render_template.assert_any_call(mock_env.return_value, 'database/postgresql/postgres-init.sql.j2', details, os.path.join('MyProject', 'backend', 'postgres-init.sql'))
        mock_render_template.assert_any_call(mock_env.return_value, 'database/postgresql/postgres-seed.py.j2', details, os.path.join('MyProject', 'backend', 'postgres-seed.py'))

    @patch('root_bricks.utils.template_renderer.render_template')
    def test_render_frontend_templates_react(self, mock_render_template):
        import os
        env = MagicMock()
        details = {'project_name': 'MyProject', 'frontend': 'React', 'backend': 'Django'}
        render_frontend_templates(env, details, 'MyProject')
        mock_render_template.assert_any_call(env, 'frontend/react/config.js.j2', details, os.path.join('MyProject', 'frontend', 'src', 'config.js'))

    @patch('root_bricks.utils.template_renderer.render_template')
    def test_render_backend_templates_django(self, mock_render_template):
        import os
        env = MagicMock()
        details = {'project_name': 'MyProject', 'backend': 'Django'}
        render_backend_templates(env, details, 'MyProject')
        mock_render_template.assert_any_call(env, 'backend/django/settings.py.j2', details, os.path.join('MyProject', 'backend', 'settings.py'))

    @patch('root_bricks.utils.template_renderer.render_template')
    def test_render_database_templates_postgresql(self, mock_render_template):
        import os
        env = MagicMock()
        details = {'project_name': 'MyProject', 'database': 'PostgreSQL', 'backend_language': 'python'}
        render_database_templates(env, details, 'MyProject')
        mock_render_template.assert_any_call(env, 'database/postgresql/postgres-config.py.j2', details, os.path.join('MyProject', 'backend', 'postgres-config.py'))

    @patch('builtins.open', new_callable=MagicMock)
    @patch('os.makedirs', return_value=None)
    def test_render_template_with_directory(self, mock_makedirs, mock_open):
        env = MagicMock()
        template = MagicMock()
        env.get_template.return_value = template
        
        # Testing with a directory path in the output path
        render_template(env, 'some_template.j2', {'key': 'value'}, 'some_dir/output_path')
        
        env.get_template.assert_called_with('some_template.j2')
        template.render.assert_called_with({'key': 'value', 'allowed_hosts': ['localhost'], 'backend_language': '',
            'blueprints': [], 'third_party_apps': [], 'custom_apps': [],
            'routes': [], 'additional_routes': []})
        mock_makedirs.assert_called_once_with('some_dir', exist_ok=True)
        mock_open.assert_called_with('some_dir/output_path', 'w')

    @patch('builtins.open', new_callable=MagicMock)
    @patch('os.makedirs', return_value=None)
    def test_render_template_without_directory(self, mock_makedirs, mock_open):
        env = MagicMock()
        template = MagicMock()
        env.get_template.return_value = template
        
        # Testing without a directory in the output path
        render_template(env, 'some_template.j2', {'key': 'value'}, 'output_path')
        
        env.get_template.assert_called_with('some_template.j2')
        template.render.assert_called_with({'key': 'value', 'allowed_hosts': ['localhost'], 'backend_language': '',
            'blueprints': [], 'third_party_apps': [], 'custom_apps': [],
            'routes': [], 'additional_routes': []})
        mock_makedirs.assert_not_called()  # os.makedirs should not be called
        mock_open.assert_called_with('output_path', 'w')

    def test_render_template_error(self):
        env = MagicMock()
        env.get_template.side_effect = Exception("Template error")
        
        with self.assertRaises(TemplateRenderingError):
            render_template(env, 'some_template.j2', {}, 'output_path')

if __name__ == '__main__':
    unittest.main()
