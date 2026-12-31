import subprocess
import os
import shutil
import logging
from jinja2 import Environment, FileSystemLoader, TemplateError
from root_bricks.core.tech_stack.frontend import base

# Setup logging configuration
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("project_setup.log"),
        logging.StreamHandler()
    ]
)

# Custom exceptions for handling specific setup errors
class DjangoSetupError(Exception):
    """Custom exception for errors during Django setup."""
    pass

class ReactSetupError(Exception):
    """Custom exception for errors during React setup."""
    pass

class DockerConfigurationError(Exception):
    """Custom exception for errors during Docker configuration setup."""
    pass

class TemplateRenderingError(Exception):
    """Custom exception for template rendering errors."""
    pass

def setup(details: dict):
    """Main setup function for the project."""
    try:
        logging.info(f"Starting setup for project: {details.get('project_name', 'Unnamed Project')}")

        # Ensure all necessary keys are present
        required_keys = ['project_name', 'debug', 'database_name', 'database_user', 'database_password', 'database_host', 'database_port']
        for key in required_keys:
            if key not in details:
                raise KeyError(f"'{key}' is missing from the project details.")

        _create_virtual_environment()
        _install_django()

        _create_django_project(details)
        _apply_migrations(details['project_name'])
        _render_django_templates(details)
        _create_docker_configuration(details)

        logging.info(f"Setup completed successfully for project: {details['project_name']}")
    except KeyError as e:
        logging.error(f"Missing configuration detail: {str(e)}")
        raise DjangoSetupError(f"Missing configuration detail: {str(e)}") from e
    except Exception as e:
        logging.error(f"Failed to set up project: {str(e)}")
        raise DjangoSetupError(f"Failed to set up project: {str(e)}") from e

def _venv_executable(name: str, venv_dir: str = '.venv') -> str:
    """Return the path to an executable inside a virtual environment across OSes."""
    bin_dir = 'Scripts' if os.name == 'nt' else 'bin'
    exe = f'{name}.exe' if os.name == 'nt' else name
    return os.path.join(venv_dir, bin_dir, exe)

def _create_virtual_environment():
    """Creates a virtual environment."""
    try:
        logging.info("Creating virtual environment...")
        import sys
        subprocess.run([sys.executable, '-m', 'venv', '.venv'], check=True)
        logging.info("Virtual environment '.venv' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create virtual environment: {str(e)}")
        raise DjangoSetupError("Failed to create virtual environment.") from e

def _install_django():
    """Installs Django using pip."""
    try:
        logging.info("Installing Django...")
        subprocess.run([_venv_executable('pip'), 'install', 'django'], check=True)
        logging.info("Django installed successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to install Django: {str(e)}")
        raise DjangoSetupError("Failed to install Django.") from e

def _create_django_project(details: dict):
    """Creates a new Django project."""
    try:
        backend_dir = os.path.join(details['project_name'], 'backend')
        django_dir = os.path.join(backend_dir, details['project_name'])

        if os.path.exists(django_dir):
            logging.warning(f"The directory '{django_dir}' already exists. Cleaning up.")
            shutil.rmtree(django_dir)  # Remove the existing directory to ensure a clean setup

        os.makedirs(backend_dir, exist_ok=True)
        logging.info(f"Creating Django project in: {backend_dir}")

        # Run Django startproject command in the context of the virtual environment
        subprocess.run([_venv_executable('django-admin'), 'startproject', details['project_name'], backend_dir], check=True)
        logging.info(f"Django project '{details['project_name']}' created successfully in: {backend_dir}.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create Django project in '{backend_dir}': {str(e)}")
        raise DjangoSetupError(f"Failed to create Django project in '{backend_dir}'.") from e

def _apply_migrations(project_name: str):
    """Applies initial migrations for the Django project."""
    original_dir = os.getcwd()
    try:
        backend_dir = os.path.join(project_name, 'backend')
        manage_py_path = os.path.join(backend_dir, 'manage.py')
        
        # Ensure the manage.py path exists
        if not os.path.isfile(manage_py_path):
            raise FileNotFoundError(f"manage.py not found in {backend_dir}")

        os.chdir(backend_dir)  # Change directory to the backend folder
        logging.info("Applying initial migrations...")
        python_exe = _venv_executable('python', os.path.join('..', '..', '.venv'))
        subprocess.run([python_exe, 'manage.py', 'migrate'], check=True)
        logging.info("Initial migrations applied successfully.")
    except FileNotFoundError as e:
        logging.error(f"File not found: {e}")
        raise DjangoSetupError(f"Failed to apply migrations: {str(e)}") from e
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to apply migrations for Django project '{project_name}': {str(e)}")
        raise DjangoSetupError(f"Failed to apply migrations for Django project '{project_name}'.") from e
    finally:
        os.chdir(original_dir)  # restore cwd even if manage.py was missing
def _render_django_templates(details: dict):
    """Renders Django-specific templates using the provided project details."""
    try:
        logging.info("Rendering Django-specific templates...")
        env = _get_jinja_env()
        render_template(
            env=env,
            template_name='backend/django/settings.py.j2',
            context=details,
            output_path=os.path.join(details['project_name'], 'backend', details['project_name'], 'settings.py')
        )
        render_template(
            env=env,
            template_name='backend/django/urls.py.j2',
            context=details,
            output_path=os.path.join(details['project_name'], 'backend', details['project_name'], 'urls.py')
        )
        logging.info("Django-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Django templates: {str(e)}")
        raise DjangoSetupError("Failed to render Django templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files."""
    try:
        backend_dir = os.path.join(details['project_name'], 'backend')
        frontend_dir = os.path.join(details['project_name'], 'frontend')

        logging.info("Creating Docker configuration for Django project...")

        debug_mode = details.get('debug', False)

        os.makedirs(backend_dir, exist_ok=True)
        # Ensure the frontend directory exists
        if not os.path.exists(frontend_dir):
            logging.info(f"Creating directory: {frontend_dir}")
            os.makedirs(frontend_dir, exist_ok=True)

        # Dockerfile for Django backend
        dockerfile_content_backend = f"""
# Use an official Python runtime as a parent image
FROM python:3.10-slim

WORKDIR /app

COPY . /app/

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

RUN python manage.py migrate

CMD ["python3", "manage.py", "runserver", "0.0.0.0:8000"]
"""

        dockerfile_path_backend = os.path.join(backend_dir, 'Dockerfile')
        with open(dockerfile_path_backend, 'w') as dockerfile:
            dockerfile.write(dockerfile_content_backend)
        logging.info("Dockerfile for Django backend created successfully.")

        # Check if docker_configuration attribute exists in the base module
        if hasattr(base, 'docker_configuration'):
            # Dockerfile for React frontend
            dockerfile_content_frontend = base.docker_configuration()  # Assuming this returns the content of Dockerfile

            dockerfile_path_frontend = os.path.join(frontend_dir, 'Dockerfile')
            with open(dockerfile_path_frontend, 'w') as dockerfile:
                dockerfile.write(dockerfile_content_frontend)
            logging.info("Dockerfile for React frontend created successfully.")
        else:
            logging.warning("No Docker configuration found for the selected frontend. Skipping Dockerfile creation for frontend.")

        # Docker Compose for both React and Django
        docker_compose_content = f"""
version: '3'

services:
  web:
    build: ./backend
    command: python3 manage.py runserver 0.0.0.0:8000
    volumes:
      - ./backend:/app
    ports:
      - "8000:8000"
    environment:
      - DEBUG={'true' if debug_mode else 'false'}
      - DATABASE_NAME={details.get('database_name', '')}
      - DATABASE_USER={details.get('database_user', '')}
      - DATABASE_PASSWORD={details.get('database_password', '')}
      - DATABASE_HOST={details.get('database_host', '')}
      - DATABASE_PORT={details.get('database_port', '')}
  react:
    build: ./frontend
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
    command: npm start
"""

        docker_compose_path = os.path.join(details['project_name'], 'docker-compose.yml')
        with open(docker_compose_path, 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except KeyError as e:
        logging.error(f"Missing configuration detail: {str(e)}")
        raise DockerConfigurationError(f"Missing configuration detail: {str(e)}") from e
    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise DockerConfigurationError("Failed to create Docker configuration.") from e
def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader

    def static_url(file_path: str) -> str:
        """Custom function to generate static URLs."""
        return f"/static/{file_path}"

    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')

    env = Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )
    env.globals['static_url'] = static_url  # Register custom function
    logging.debug("Custom function 'static_url' registered in Jinja2 environment.")
    return env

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
    except TemplateError as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise TemplateRenderingError(f"Failed to render template '{template_name}'.") from e

if __name__ == "__main__":
    # Example usage for testing the setup
    details = {
        'project_name': 'hell',
        'secret_key': 'supersecretkey',
        'debug': True,
        'allowed_hosts': ['localhost', '127.0.0.1'],
        'database_engine': 'django.db.backends.postgresql',
        'database_name': 'mydatabase',
        'database_user': 'user',
        'database_password': 'password',
        'database_host': 'localhost',
        'database_port': '5432'
    }
    setup(details)
