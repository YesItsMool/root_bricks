import os
import logging
from jinja2 import Environment, FileSystemLoader, select_autoescape, TemplateNotFound

# Setup logging configuration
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

def static_url(path):
    """Helper function to generate static URLs in templates."""
    return f"/static/{path}"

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
        template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../templates'))
        
        # Check if the template directory exists
        if not os.path.exists(template_dir):
            logging.error(f"Template directory does not exist: {template_dir}")
            raise TemplateRenderingError(f"Template directory does not exist: {template_dir}")

        # Initialize the Jinja2 environment
        env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml', 'j2'])
        )

        # Add static_url to the Jinja2 environment globals
        env.globals['static_url'] = static_url
        
        # Set base output directory as the project name
        base_output_dir = details['project_name']
        
        # Ensure the base output directory exists
        os.makedirs(base_output_dir, exist_ok=True)
        
        # Render common files
        render_template(env, 'common/README.md.j2', details, os.path.join(base_output_dir, 'README.md'))
        render_template(env, 'common/.gitignore.j2', details, os.path.join(base_output_dir, '.gitignore'))
        
        # Render frontend templates
        if details.get('frontend') and details['frontend'].lower() != 'none':
            render_frontend_templates(env, details, base_output_dir)
        
        # Render backend templates
        if details.get('backend') and details['backend'].lower() != 'none':
            render_backend_templates(env, details, base_output_dir)
        
        # Render database templates
        if details.get('database') and details['database'].lower() != 'none':
            render_database_templates(env, details, base_output_dir)
        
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
        context (dict): The context to render the template with. Optional keys
            such as ``blueprints``, ``third_party_apps``, ``routes`` and
            ``additional_routes`` are automatically initialised to empty lists
            if not supplied.
        output_path (str): The output file path.
    
    Raises:
        TemplateRenderingError: If the template cannot be rendered.
    """
    try:
        context = dict(context)  # don't mutate the caller's dict with defaults
        # Ensure context variables are defined
        # Provide sane defaults for commonly used optional values so that
        # templates can safely iterate over them without raising errors.
        context.setdefault('allowed_hosts', ['localhost'])  # Default to localhost if not set
        context.setdefault('backend_language', '')
        context.setdefault('blueprints', [])
        context.setdefault('third_party_apps', [])
        context.setdefault('custom_apps', [])
        context.setdefault('routes', [])
        context.setdefault('additional_routes', [])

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
    except TemplateNotFound:
        logging.error(f"Template not found: {template_name}")
        raise TemplateRenderingError(f"Template not found: {template_name}")
    except Exception as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise TemplateRenderingError(f"Failed to render template '{template_name}'.") from e

def render_frontend_templates(env: Environment, details: dict, base_output_dir: str):
    """
    Renders frontend-specific templates based on the selected frontend technology and backend type.
    
    Args:
        env (Environment): The Jinja2 environment for rendering templates.
        details (dict): A dictionary containing project details such as project name, frontend, backend, and other configurations.
        base_output_dir (str): The base output directory for the rendered files.
    
    Raises:
        TemplateRenderingError: If rendering of any template fails.
    """
    try:
        frontend = details['frontend'].lower()

        if frontend == 'base':
            render_base_frontend_templates(env, details)
        elif frontend == 'react':
            # React templates are typically placed in a 'frontend' folder
            output_dir = os.path.join(base_output_dir, 'frontend')
            render_template(env, 'frontend/react/config.js.j2', details, os.path.join(output_dir, 'src', 'config.js'))
            render_template(env, 'frontend/react/index.html.j2', details, os.path.join(output_dir, 'public', 'index.html'))
            render_template(env, 'frontend/react/index.js.j2', details, os.path.join(output_dir, 'src', 'index.js'))
            render_template(env, 'frontend/react/app.js.j2', details, os.path.join(output_dir, 'src', 'app.js'))
            render_template(env, 'frontend/react/package.json.j2', details, os.path.join(output_dir, 'package.json'))

        elif frontend == 'angular':
            output_dir = os.path.join(base_output_dir, 'frontend')
            render_template(env, 'frontend/angular/angular.json.j2', details, os.path.join(output_dir, 'angular.json'))
            render_template(env, 'frontend/angular/app.component.css.j2', details, os.path.join(output_dir, 'src', 'app', 'app.component.css'))
            render_template(env, 'frontend/angular/app.component.ts.j2', details, os.path.join(output_dir, 'src', 'app', 'app.component.ts'))
            render_template(env, 'frontend/angular/app.module.ts.j2', details, os.path.join(output_dir, 'src', 'app', 'app.module.ts'))
            render_template(env, 'frontend/angular/index.html.j2', details, os.path.join(output_dir, 'src', 'index.html'))
            render_template(env, 'frontend/angular/main.ts.j2', details, os.path.join(output_dir, 'src', 'main.ts'))
            render_template(env, 'frontend/angular/package.json.j2', details, os.path.join(output_dir, 'package.json'))
            render_template(env, 'frontend/angular/styles.css.j2', details, os.path.join(output_dir, 'src', 'styles.css'))

        elif frontend == 'vue':
            output_dir = os.path.join(base_output_dir, 'frontend')
            render_template(env, 'frontend/vue/vue.config.js.j2', details, os.path.join(output_dir, 'vue.config.js'))
            render_template(env, 'frontend/vue/main.js.j2', details, os.path.join(output_dir, 'src', 'main.js'))
            render_template(env, 'frontend/vue/App.vue.j2', details, os.path.join(output_dir, 'src', 'App.vue'))
            render_template(env, 'frontend/vue/index.html.j2', details, os.path.join(output_dir, 'public', 'index.html'))
            render_template(env, 'frontend/vue/package.json.j2', details, os.path.join(output_dir, 'package.json'))
            render_template(env, 'frontend/vue/router.js.j2', details, os.path.join(output_dir, 'src', 'router.js'))
            render_template(env, 'frontend/vue/store.js.j2', details, os.path.join(output_dir, 'src', 'store.js'))

        else:
            logging.warning(f"Unknown frontend: {frontend}")
            raise TemplateRenderingError(f"Unknown frontend: {frontend}")

    except Exception as e:
        logging.error(f"Failed to render frontend templates for {frontend}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render frontend templates for {frontend}.") from e

def render_base_frontend_templates(env: Environment, details: dict):
    """Renders Base frontend-specific templates based on backend type."""
    project_dir = details['project_name']
    backend = details['backend'].lower()

    # Determine the correct directories based on the backend
    if backend == 'django':
        base_output_dir = os.path.join(project_dir, 'backend', 'templates')
        css_dir = os.path.join(project_dir, 'backend', 'static', 'css')
        js_dir = os.path.join(project_dir, 'backend', 'static', 'js')
    elif backend == 'flask':
        base_output_dir = os.path.join(project_dir, 'backend', 'app', 'templates')
        css_dir = os.path.join(project_dir, 'backend', 'app', 'static', 'css')
        js_dir = os.path.join(project_dir, 'backend', 'app', 'static', 'js')
    elif backend == 'express':
        base_output_dir = os.path.join(project_dir, 'frontend')
        css_dir = os.path.join(project_dir, 'frontend', 'css')
        js_dir = os.path.join(project_dir, 'frontend', 'js')
    elif backend == 'spring':
        base_output_dir = os.path.join(project_dir, 'src', 'main', 'resources', 'templates')
        css_dir = os.path.join(project_dir, 'src', 'main', 'resources', 'static', 'css')
        js_dir = os.path.join(project_dir, 'src', 'main', 'resources', 'static', 'js')
    elif backend == 'php':
        base_output_dir = os.path.join(project_dir, 'public')
        css_dir = os.path.join(project_dir, 'public', 'css')
        js_dir = os.path.join(project_dir, 'public', 'js')
    else:
        raise TemplateRenderingError(f"Unsupported backend '{backend}' for Base frontend template rendering.")

    # Render the templates
    render_template(env, 'frontend/base/base.html.j2', details, os.path.join(base_output_dir, 'index.html'))
    render_template(env, 'frontend/base/main.css.j2', details, os.path.join(css_dir, 'styles.css'))
    render_template(env, 'frontend/base/main.js.j2', details, os.path.join(js_dir, 'scripts.js'))

    logging.info("Base frontend-specific templates rendered successfully to correct locations.")

def render_backend_templates(env: Environment, details: dict, base_output_dir: str):
    """Renders backend-specific templates."""
    try:
        backend = details['backend'].lower()
        output_dir = os.path.join(base_output_dir, 'backend')

        if backend == 'django':
            render_template(env, 'backend/django/settings.py.j2', details, os.path.join(output_dir, 'settings.py'))
            render_template(env, 'backend/django/urls.py.j2', details, os.path.join(output_dir, 'urls.py'))
        elif backend == 'flask':
            app_dir = os.path.join(output_dir, 'app')
            render_template(env, 'backend/flask/app.py.j2', details, os.path.join(app_dir, 'app.py'))
            render_template(env, 'backend/flask/config.py.j2', details, os.path.join(app_dir, 'config.py'))
            render_template(env, 'backend/flask/requirements.txt.j2', details, os.path.join(output_dir, 'requirements.txt'))
            render_template(env, 'backend/flask/run.py.j2', details, os.path.join(output_dir, 'run.py'))
        elif backend == 'express':
            render_template(env, 'backend/express/app.js.j2', details, os.path.join(output_dir, 'app.js'))
            render_template(env, 'backend/express/config.js.j2', details, os.path.join(output_dir, 'config.js'))
            render_template(env, 'backend/express/routes.js.j2', details, os.path.join(output_dir, 'routes.js'))
            render_template(env, 'backend/express/package.json.j2', details, os.path.join(output_dir, 'package.json'))
        elif backend == 'php':
            render_template(env, 'backend/php/composer.json.j2', details, os.path.join(output_dir, 'composer.json'))
            render_template(env, 'backend/php/config.php.j2', details, os.path.join(output_dir, 'config.php'))
            render_template(env, 'backend/php/index.php.j2', details, os.path.join(output_dir, 'index.php'))
            render_template(env, 'backend/php/routes.php.j2', details, os.path.join(output_dir, 'routes.php'))
        elif backend == 'spring':
            render_template(env, 'backend/spring/application.properties.j2', details, os.path.join(output_dir, 'application.properties'))
            render_template(env, 'backend/spring/Controller.java.j2', details, os.path.join(output_dir, 'Controller.java'))
            render_template(env, 'backend/spring/MainApplication.java.j2', details, os.path.join(output_dir, 'MainApplication.java'))
            render_template(env, 'backend/spring/pom.xml.j2', details, os.path.join(output_dir, 'pom.xml'))
        else:
            logging.warning(f"Unknown backend: {details['backend']}")
            raise TemplateRenderingError(f"Unknown backend: {details['backend']}")
    except Exception as e:
        logging.error(f"Failed to render backend templates for {details['backend']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render backend templates for {details['backend']}.") from e

def render_database_templates(env: Environment, details: dict, base_output_dir: str):
    """Renders database-specific templates based on backend language and database choice."""
    try:
        backend_language = (details.get('backend_language') or '').lower()
        if not backend_language:
            # CLI details carry the backend framework, not its language;
            # derive it (same mapping as cli.interactive.determine_backend_language).
            backend_language = {
                'django': 'python', 'flask': 'python',
                'express': 'javascript', 'spring': 'java', 'php': 'php',
            }.get((details.get('backend') or '').lower(), '')
        database = details.get('database', '').lower()
        output_dir = os.path.join(base_output_dir, 'backend')

        if backend_language not in ['javascript', 'python', 'java', 'php']:
            logging.warning(f"Unknown backend language: {backend_language}")
            raise TemplateRenderingError(f"Unknown backend language: {backend_language}")

        if database == 'mongodb':
            if backend_language == 'javascript':
                render_template(env, 'database/mongodb/mongo-config.js.j2', details, os.path.join(output_dir, 'mongo-config.js'))
                render_template(env, 'database/mongodb/mongodb-init.js.j2', details, os.path.join(output_dir, 'mongodb-init.js'))
            elif backend_language == 'python':
                render_template(env, 'database/mongodb/mongo-config.py.j2', details, os.path.join(output_dir, 'mongo-config.py'))
                render_template(env, 'database/mongodb/mongodb-init.py.j2', details, os.path.join(output_dir, 'mongodb-init.py'))
            elif backend_language == 'java':
                render_template(env, 'database/mongodb/mongo-config.java.j2', details, os.path.join(output_dir, 'mongo-config.java'))
                render_template(env, 'database/mongodb/mongodb-init.java.j2', details, os.path.join(output_dir, 'mongodb-init.java'))

        elif database == 'mysql':
            if backend_language == 'javascript':
                render_template(env, 'database/mysql/mysql-config.js.j2', details, os.path.join(output_dir, 'mysql-config.js'))
                render_template(env, 'database/mysql/mysql-init.js.j2', details, os.path.join(output_dir, 'mysql-init.js'))
            elif backend_language == 'python':
                render_template(env, 'database/mysql/mysql-config.py.j2', details, os.path.join(output_dir, 'mysql-config.py'))
                render_template(env, 'database/mysql/mysql-init.py.j2', details, os.path.join(output_dir, 'mysql-init.py'))
            elif backend_language == 'java':
                render_template(env, 'database/mysql/mysql-config.java.j2', details, os.path.join(output_dir, 'mysql-config.java'))
                render_template(env, 'database/mysql/mysql-init.java.j2', details, os.path.join(output_dir, 'mysql-init.java'))

        elif database == 'postgresql':
            if backend_language == 'javascript':
                render_template(env, 'database/postgresql/postgres-config.js.j2', details, os.path.join(output_dir, 'postgres-config.js'))
                render_template(env, 'database/postgresql/postgres-init.sql.j2', details, os.path.join(output_dir, 'postgres-init.sql'))
                render_template(env, 'database/postgresql/postgres-seed.js.j2', details, os.path.join(output_dir, 'postgres-seed.js'))
            elif backend_language == 'python':
                render_template(env, 'database/postgresql/postgres-config.py.j2', details, os.path.join(output_dir, 'postgres-config.py'))
                render_template(env, 'database/postgresql/postgres-init.sql.j2', details, os.path.join(output_dir, 'postgres-init.sql'))
                render_template(env, 'database/postgresql/postgres-seed.py.j2', details, os.path.join(output_dir, 'postgres-seed.py'))
            elif backend_language == 'java':
                render_template(env, 'database/postgresql/postgres-config.java.j2', details, os.path.join(output_dir, 'postgres-config.java'))
                render_template(env, 'database/postgresql/postgres-init.sql.j2', details, os.path.join(output_dir, 'postgres-init.sql'))
                render_template(env, 'database/postgresql/postgres-seed.java.j2', details, os.path.join(output_dir, 'postgres-seed.java'))
            elif backend_language == 'php':
                try:
                    render_template(env, 'database/postgresql/postgres-config.php.j2', details, os.path.join(output_dir, 'postgres-config.php'))
                    render_template(env, 'database/postgresql/postgres-init.sql.j2', details, os.path.join(output_dir, 'postgres-init.sql'))
                    render_template(env, 'database/postgresql/postgres-seed.php.j2', details, os.path.join(output_dir, 'postgres-seed.php'))
                except TemplateNotFound:
                    logging.warning("One or more PHP/PostgreSQL templates are missing. Please check template availability.")

        elif database == 'sqlite':
            if backend_language == 'javascript':
                render_template(env, 'database/sqlite/sqlite-config.js.j2', details, os.path.join(output_dir, 'sqlite-config.js'))
                render_template(env, 'database/sqlite/sqlite-init.sql.j2', details, os.path.join(output_dir, 'sqlite-init.sql'))
            elif backend_language == 'python':
                render_template(env, 'database/sqlite/sqlite-config.py.j2', details, os.path.join(output_dir, 'sqlite-config.py'))
                render_template(env, 'database/sqlite/sqlite-init.sql.j2', details, os.path.join(output_dir, 'sqlite-init.sql'))
            elif backend_language == 'java':
                render_template(env, 'database/sqlite/sqlite-config.java.j2', details, os.path.join(output_dir, 'sqlite-config.java'))
                render_template(env, 'database/sqlite/sqlite-init.sql.j2', details, os.path.join(output_dir, 'sqlite-init.sql'))

        else:
            logging.warning(f"Unknown database: {database}")
            raise TemplateRenderingError(f"Unknown database: {database}")

        logging.info(f"Rendered database templates for {database} with {backend_language} backend.")
        
    except Exception as e:
        logging.error(f"Failed to render database templates for {details.get('database')} with {details.get('backend_language')} backend: {str(e)}")
        raise TemplateRenderingError(f"Failed to render database templates for {details.get('database')} with {details.get('backend_language')} backend.") from e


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
