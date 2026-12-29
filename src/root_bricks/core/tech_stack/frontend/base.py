import os
import logging
from jinja2 import Environment, FileSystemLoader
from root_bricks.utils.template_renderer import render_template, static_url

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("base_setup.log"),
        logging.StreamHandler()
    ]
)

class BaseSetupError(Exception):
    """Custom exception for errors during Base frontend setup."""
    pass

def setup(details: dict):
    """
    Sets up a basic web project structure with HTML, CSS, and JavaScript.

    Args:
        details (dict): A dictionary containing project details such as project name, backend type, and environment.

    Raises:
        BaseSetupError: If the setup process fails.
    """
    try:
        logging.info(f"Starting Base frontend setup for project: {details['project_name']}")

        # Step 1: Create the basic project structure based on backend type
        _create_base_project(details)

        # Step 2: Render Base-specific templates to the correct locations
        _render_base_templates(details)

        # Step 3: Create Docker configuration for the Base project
        _create_docker_configuration(details)

        logging.info(f"Base frontend setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up Base frontend: {str(e)}")
        raise BaseSetupError(f"Failed to set up Base frontend: {str(e)}") from e

def _create_base_project(details: dict):
    """Creates the basic web project structure based on backend type."""
    try:
        project_name = details['project_name']
        backend = (details.get('backend') or '').lower()

        logging.info(f"Creating Base frontend project structure for: {project_name} with backend: {backend}")

        # Determine the correct directories based on the backend
        if backend == 'django':
            os.makedirs(os.path.join(project_name, 'backend', 'templates'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'backend', 'static', 'css'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'backend', 'static', 'js'), exist_ok=True)
        elif backend == 'flask':
            os.makedirs(os.path.join(project_name, 'backend', 'app', 'templates'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'backend', 'app', 'static', 'css'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'backend', 'app', 'static', 'js'), exist_ok=True)
        elif backend == 'express':
            os.makedirs(os.path.join(project_name, 'frontend'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'frontend', 'css'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'frontend', 'js'), exist_ok=True)
        elif backend == 'spring':
            os.makedirs(os.path.join(project_name, 'src', 'main', 'resources', 'templates'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'src', 'main', 'resources', 'static', 'css'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'src', 'main', 'resources', 'static', 'js'), exist_ok=True)
        elif backend == 'php':
            os.makedirs(os.path.join(project_name, 'public'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'public', 'css'), exist_ok=True)
            os.makedirs(os.path.join(project_name, 'public', 'js'), exist_ok=True)
        else:
            raise BaseSetupError(f"Unsupported backend '{backend}' for Base frontend project structure creation.")

        logging.info(f"Base frontend project structure for '{project_name}' created successfully.")
    except Exception as e:
        logging.error(f"Failed to create Base frontend project structure: {str(e)}")
        raise BaseSetupError(f"Failed to create Base frontend project structure.") from e

def _render_base_templates(details: dict):
    """Renders Base frontend-specific templates using the provided project details."""
    try:
        logging.info("Rendering Base frontend-specific templates...")
        env = _get_jinja_env()
        env.globals['static_url'] = static_url
        
        project_name = details['project_name']
        backend = (details.get('backend') or '').lower()

        # Determine the correct directories based on the backend
        if backend == 'django':
            base_output_dir = os.path.join(project_name, 'backend', 'templates')
            css_dir = os.path.join(project_name, 'backend', 'static', 'css')
            js_dir = os.path.join(project_name, 'backend', 'static', 'js')
        elif backend == 'flask':
            base_output_dir = os.path.join(project_name, 'backend', 'app', 'templates')
            css_dir = os.path.join(project_name, 'backend', 'app', 'static', 'css')
            js_dir = os.path.join(project_name, 'backend', 'app', 'static', 'js')
        elif backend == 'express':
            base_output_dir = os.path.join(project_name, 'frontend')
            css_dir = os.path.join(project_name, 'frontend', 'css')
            js_dir = os.path.join(project_name, 'frontend', 'js')
        elif backend == 'spring':
            base_output_dir = os.path.join(project_name, 'src', 'main', 'resources', 'templates')
            css_dir = os.path.join(project_name, 'src', 'main', 'resources', 'static', 'css')
            js_dir = os.path.join(project_name, 'src', 'main', 'resources', 'static', 'js')
        elif backend == 'php':
            base_output_dir = os.path.join(project_name, 'public')
            css_dir = os.path.join(project_name, 'public', 'css')
            js_dir = os.path.join(project_name, 'public', 'js')
        else:
            raise BaseSetupError(f"Unsupported backend '{backend}' for Base frontend template rendering.")

        # Render the templates in the correct directories
        render_template(
            env=env,
            template_name='frontend/base/base.html.j2',
            context=details,
            output_path=os.path.join(base_output_dir, 'index.html')
        )
        render_template(
            env=env,
            template_name='frontend/base/main.css.j2',
            context=details,
            output_path=os.path.join(css_dir, 'styles.css')
        )
        render_template(
            env=env,
            template_name='frontend/base/main.js.j2',
            context=details,
            output_path=os.path.join(js_dir, 'scripts.js')
        )

        logging.info("Base frontend-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Base frontend templates: {str(e)}")
        raise BaseSetupError(f"Failed to render Base frontend templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the Base frontend project."""
    try:
        logging.info("Creating Docker configuration for Base frontend project...")

        dockerfile_content = """
# Use the official Nginx image for static web serving
FROM nginx:alpine

# Copy the build output to replace the default Nginx contents
COPY . /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
"""

        docker_compose_content = """
version: '3'
services:
  web:
    image: nginx:alpine
    ports:
      - "8080:80"
    volumes:
      - .:/usr/share/nginx/html
    command: nginx -g 'daemon off;'
"""

        # Write Dockerfile
        with open(os.path.join(details['project_name'], 'Dockerfile'), 'w') as dockerfile:
            dockerfile.write(dockerfile_content.strip())
        logging.info("Dockerfile created successfully.")

        # Write docker-compose.yml
        with open(os.path.join(details['project_name'], 'docker-compose.yml'), 'w') as docker_compose:
            docker_compose.write(docker_compose_content.strip())
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise BaseSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    try:
        template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../templates'))
        env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=True
        )
        logging.info("Jinja2 environment configured successfully.")
        return env
    except Exception as e:
        logging.error(f"Failed to configure Jinja2 environment: {str(e)}")
        raise BaseSetupError("Failed to configure Jinja2 environment.") from e

if __name__ == "__main__":
    # Example usage for testing the Base frontend setup
    details = {
        'project_name': 'mybaseapp',
        'backend': 'flask',  # Example backend, change as needed
        'environment': 'development'
    }
    setup(details)
