# src/root_bricks/utils/template_renderer.py

import os
import logging
from jinja2 import Environment, FileSystemLoader, select_autoescape

logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("template_renderer.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

class TemplateRenderingError(Exception):
    """Custom exception for template rendering errors."""
    pass

def render_project_templates(details: dict):
    """
    Renders project templates based on the selected technologies.
    
    Args:
        details (dict): Project details including frontend, backend, database, and other configuration options.
    
    Raises:
        TemplateRenderingError: If template rendering fails.
    """
    logging.info("Starting template rendering...")
    
    try:
        # Define the template directory path
        template_dir = os.path.join(os.path.dirname(__file__), '../../templates')
        
        # Initialize the Jinja2 environment
        env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml', 'j2'])
        )
        
        # Render common files
        render_template(env, 'common/README.md.j2', details, 'README.md')
        render_template(env, 'common/.gitignore.j2', details, '.gitignore')
        
        # Render frontend templates
        if details['frontend'] != 'None':
            render_frontend_templates(env, details)
        
        # Render backend templates
        if details['backend'] != 'None':
            render_backend_templates(env, details)
        
        # Render database templates
        if details['database'] != 'None':
            render_database_templates(env, details)
        
        logging.info("Template rendering completed successfully.")
    except Exception as e:
        logging.error(f"Error during template rendering: {str(e)}")
        raise TemplateRenderingError(f"Template rendering failed: {str(e)}") from e

def render_template(env: Environment, template_name: str, context: dict, output_path: str):
    """
    Renders a single template file with the given context.
    
    Args:
        env (Environment): The Jinja2 environment.
        template_name (str): The name of the template file.
        context (dict): The context to render the template with.
        output_path (str): The output file path.
    
    Raises:
        TemplateRenderingError: If the template cannot be rendered.
    """
    try:
        template = env.get_template(template_name)
        rendered_content = template.render(context)
        
        # Ensure the output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # Write the rendered content to the output file
        with open(output_path, 'w') as f:
            f.write(rendered_content)
        logging.info(f"Rendered template '{template_name}' to '{output_path}'")
    except Exception as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise TemplateRenderingError(f"Failed to render template '{template_name}'.") from e

def render_frontend_templates(env: Environment, details: dict):
    """Renders frontend-specific templates."""
    try:
        frontend = details['frontend'].lower()
        
        if frontend == 'react':
            render_template(env, 'frontend/react/config.js.j2', details, 'frontend/config.js')
            render_template(env, 'frontend/react/index.html.j2', details, 'frontend/index.html')
        elif frontend == 'angular':
            render_template(env, 'frontend/angular/angular.json.j2', details, 'frontend/angular.json')
            render_template(env, 'frontend/angular/main.ts.j2', details, 'frontend/src/main.ts')
            render_template(env, 'frontend/angular/index.html.j2', details, 'frontend/src/index.html')
            render_template(env, 'frontend/angular/styles.css.j2', details, 'frontend/src/styles.css')
        elif frontend == 'vue':
            render_template(env, 'frontend/vue/vue.config.js.j2', details, 'frontend/vue.config.js')
            render_template(env, 'frontend/vue/main.js.j2', details, 'frontend/src/main.js')
            render_template(env, 'frontend/vue/App.vue.j2', details, 'frontend/src/App.vue')
            render_template(env, 'frontend/vue/index.html.j2', details, 'frontend/public/index.html')
        else:
            logging.warning(f"Unknown frontend: {details['frontend']}")
            raise TemplateRenderingError(f"Unknown frontend: {details['frontend']}")
    except Exception as e:
        logging.error(f"Failed to render frontend templates for {details['frontend']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render frontend templates for {details['frontend']}.") from e

def render_backend_templates(env: Environment, details: dict):
    """Renders backend-specific templates."""
    try:
        backend = details['backend'].lower()
        
        if backend == 'django':
            render_template(env, 'backend/django/settings.py.j2', details, 'backend/settings.py')
            render_template(env, 'backend/django/urls.py.j2', details, 'backend/urls.py')
        elif backend == 'flask':
            render_template(env, 'backend/flask/app.py.j2', details, 'backend/app.py')
            render_template(env, 'backend/flask/config.py.j2', details, 'backend/config.py')
            render_template(env, 'backend/flask/requirements.txt.j2', details, 'backend/requirements.txt')
            render_template(env, 'backend/flask/run.py.j2', details, 'backend/run.py')
        elif backend == 'express':
            render_template(env, 'backend/express/app.js.j2', details, 'backend/app.js')
            render_template(env, 'backend/express/config.js.j2', details, 'backend/config.js')
            render_template(env, 'backend/express/routes.js.j2', details, 'backend/routes.js')
            render_template(env, 'backend/express/package.json.j2', details, 'backend/package.json')
        else:
            logging.warning(f"Unknown backend: {details['backend']}")
            raise TemplateRenderingError(f"Unknown backend: {details['backend']}")
    except Exception as e:
        logging.error(f"Failed to render backend templates for {details['backend']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render backend templates for {details['backend']}.") from e

def render_database_templates(env: Environment, details: dict):
    """Renders database-specific templates."""
    try:
        database = details['database'].lower()
        
        if database == 'postgresql':
            render_template(env, 'database/postgresql/config.py.j2', details, 'backend/database_config.py')
        elif database == 'mysql':
            render_template(env, 'database/mysql/config.py.j2', details, 'backend/database_config.py')
        elif database == 'sqlite':
            render_template(env, 'database/sqlite/config.py.j2', details, 'backend/database_config.py')
        elif database == 'mongodb':
            render_template(env, 'database/mongodb/config.py.j2', details, 'backend/database_config.py')
            render_template(env, 'database/mongodb/connection.js.j2', details, 'backend/connection.js')
        else:
            logging.warning(f"Unknown database: {details['database']}")
            raise TemplateRenderingError(f"Unknown database: {details['database']}")
    except Exception as e:
        logging.error(f"Failed to render database templates for {details['database']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render database templates for {details['database']}.") from e

if __name__ == "__main__":
    # Example usage
    details = {
        'project_name': 'MyProject',
        'project_description': 'A sample project',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'secret_key': 'supersecretkey',
        'debug': True,
        'allowed_hosts': ['localhost', '127.0.0.1'],
        'database_engine': 'postgresql',
        'database_name': 'mydatabase',
        'database_user': 'user',
        'database_password': 'password',
        'database_host': 'localhost',
        'database_port': '5432',
        'api_url': 'http://localhost:8000',
        'repository_url': 'https://github.com/myusername/myproject',
        'license': 'MIT',
        'author': 'Your Name'
    }
    render_project_templates(details)
