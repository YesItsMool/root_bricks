# src/root_bricks/core/tech_stack/backend/flask.py

import subprocess
import os
import logging
from src.root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("flask_setup.log"),
        logging.StreamHandler()
    ]
)

class FlaskSetupError(Exception):
    """Custom exception for errors during Flask setup."""
    pass

def setup(details: dict):
    """
    Sets up a Flask project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name, environment, and others.

    Raises:
        FlaskSetupError: If the Flask setup process fails.
    """
    try:
        logging.info(f"Starting Flask setup for project: {details['project_name']}")

        # Step 1: Install Flask and dependencies
        _install_flask()

        # Step 2: Create the Flask project structure
        _create_flask_project(details['project_name'])

        # Step 3: Render Flask-specific templates
        _render_flask_templates(details)

        # Step 4: Create Docker configuration for Flask
        _create_docker_configuration(details)

        logging.info(f"Flask setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up Flask: {str(e)}")
        raise FlaskSetupError(f"Failed to set up Flask: {str(e)}") from e

def _install_flask():
    """Installs Flask and its dependencies using pip."""
    try:
        logging.info("Installing Flask and its dependencies...")
        subprocess.run(['pip', 'install', 'flask'], check=True)
        logging.info("Flask installed successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to install Flask: {str(e)}")
        raise FlaskSetupError("Failed to install Flask.") from e

def _create_flask_project(project_name: str):
    """Creates the Flask project structure."""
    try:
        logging.info(f"Creating Flask project structure for: {project_name}")
        os.makedirs(os.path.join(project_name, 'backend', 'app'), exist_ok=True)
        logging.info(f"Flask project structure for '{project_name}' created successfully.")
    except OSError as e:
        logging.error(f"Failed to create Flask project structure '{project_name}': {str(e)}")
        raise FlaskSetupError(f"Failed to create Flask project structure '{project_name}'.") from e

def _render_flask_templates(details: dict):
    """Renders Flask-specific templates using the provided project details."""
    try:
        logging.info("Rendering Flask-specific templates...")
        backend_app_dir = os.path.join(details['project_name'], 'backend', 'app')
        backend_dir = os.path.join(details['project_name'], 'backend')        
        render_template(
            env=_get_jinja_env(),
            template_name='backend/flask/app.py.j2',
            context=details,
            output_path=os.path.join(backend_app_dir, 'app.py')
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/flask/config.py.j2',
            context=details,
            output_path=os.path.join(backend_app_dir, 'config.py')
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/flask/run.py.j2',
            context=details,
            output_path=os.path.join(backend_dir, 'run.py')
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/flask/requirements.txt.j2',
            context=details,
            output_path=os.path.join(backend_dir, 'requirements.txt')
        )
        logging.info("Flask-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Flask templates: {str(e)}")
        raise FlaskSetupError(f"Failed to render Flask templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the Flask project."""
    try:
        logging.info("Creating Docker configuration for Flask project...")

        dockerfile_content = f"""
# Use the official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app/

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Make port 5000 available to the world outside this container
EXPOSE 5000

# Define environment variable
ENV FLASK_APP=app
ENV FLASK_ENV={details['environment']}

# Run the application
CMD ["flask", "run", "--host=0.0.0.0"]
"""

        with open(f"{details['project_name']}/Dockerfile", 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")

        docker_compose_content = f"""
version: '3'
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV={details['environment']}
    volumes:
      - .:/app
"""

        with open(f"{details['project_name']}/docker-compose.yml", 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise FlaskSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the Flask setup
    details = {
        'project_name': 'myflaskapp',
        'environment': 'development',
        'secret_key': 'supersecretkey'
    }
    setup(details)
