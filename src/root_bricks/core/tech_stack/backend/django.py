# src/root_bricks/core/tech_stack/backend/django.py

import subprocess
import os
import logging
from src.root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("django_setup.log"),
        logging.StreamHandler()
    ]
)

class DjangoSetupError(Exception):
    """Custom exception for errors during Django setup."""
    pass

def setup(details: dict):
    """
    Sets up a Django project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name, database, and others.

    Raises:
        DjangoSetupError: If the Django setup process fails.
    """
    try:
        logging.info(f"Starting Django setup for project: {details['project_name']}")

        # Step 1: Install Django
        _install_django()

        # Step 2: Create Django project
        _create_django_project(details['project_name'])

        # Step 3: Apply initial migrations
        _apply_migrations(details['project_name'])

        # Step 4: Render Django-specific templates
        _render_django_templates(details)

        # Step 5: Create Docker configuration
        _create_docker_configuration(details)

        logging.info(f"Django setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up Django: {str(e)}")
        raise DjangoSetupError(f"Failed to set up Django: {str(e)}") from e

def _install_django():
    """Installs Django using pip."""
    try:
        logging.info("Installing Django...")
        subprocess.run(['pip', 'install', 'django'], check=True)
        logging.info("Django installed successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to install Django: {str(e)}")
        raise DjangoSetupError("Failed to install Django.") from e

def _create_django_project(project_name: str):
    """Creates a new Django project."""
    try:
        logging.info(f"Creating Django project: {project_name}")
        subprocess.run(['django-admin', 'startproject', project_name], check=True)
        logging.info(f"Django project '{project_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create Django project '{project_name}': {str(e)}")
        raise DjangoSetupError(f"Failed to create Django project '{project_name}'.") from e

def _apply_migrations(project_name: str):
    """Applies initial migrations for the Django project."""
    try:
        os.chdir(project_name)
        logging.info("Applying initial migrations...")
        subprocess.run(['python', 'manage.py', 'migrate'], check=True)
        logging.info("Initial migrations applied successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to apply migrations for Django project '{project_name}': {str(e)}")
        raise DjangoSetupError(f"Failed to apply migrations for Django project '{project_name}'.") from e
    finally:
        os.chdir('..')

def _render_django_templates(details: dict):
    """Renders Django-specific templates using the provided project details."""
    try:
        logging.info("Rendering Django-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='backend/django/settings.py.j2',
            context=details,
            output_path=f"{details['project_name']}/settings.py"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/django/urls.py.j2',
            context=details,
            output_path=f"{details['project_name']}/urls.py"
        )
        logging.info("Django-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Django templates: {str(e)}")
        raise DjangoSetupError(f"Failed to render Django templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files."""
    try:
        logging.info("Creating Docker configuration for Django project...")

        dockerfile_content = f"""
# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app/

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Make port 8000 available to the world outside this container
EXPOSE 8000

# Run manage.py migrate to apply migrations
RUN python manage.py migrate

# Define environment variable
ENV NAME {details['project_name']}

# Run the application
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
"""

        with open('Dockerfile', 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")

        docker_compose_content = f"""
version: '3'

services:
  web:
    build: .
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    environment:
      - DEBUG={details['debug']}
      - DATABASE_NAME={details['database_name']}
      - DATABASE_USER={details['database_user']}
      - DATABASE_PASSWORD={details['database_password']}
      - DATABASE_HOST={details['database_host']}
      - DATABASE_PORT={details['database_port']}
"""

        with open('docker-compose.yml', 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise DjangoSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the Django setup
    details = {
        'project_name': 'mydjangoapp',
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
