# src/root_bricks/core/tech_stack/frontend/angular.py

import subprocess
import os
import logging
from src.root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("angular_setup.log"),
        logging.StreamHandler()
    ]
)

class AngularSetupError(Exception):
    """Custom exception for errors during Angular setup."""
    pass

def setup(details: dict):
    """
    Sets up an Angular project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name and environment.

    Raises:
        AngularSetupError: If the Angular setup process fails.
    """
    try:
        logging.info(f"Starting Angular setup for project: {details['project_name']}")

        # Step 1: Check if Node.js and npm are installed
        _check_required_tools()

        # Step 2: Create the Angular project using Angular CLI
        _create_angular_project(details['project_name'])

        # Step 3: Render Angular-specific templates
        _render_angular_templates(details)

        # Step 4: Create Docker configuration for Angular
        _create_docker_configuration(details)

        logging.info(f"Angular setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up Angular: {str(e)}")
        raise AngularSetupError(f"Failed to set up Angular: {str(e)}") from e

def _check_required_tools():
    """Checks if Node.js and npm are installed."""
    try:
        logging.info("Checking if Node.js and npm are installed...")
        subprocess.run(['node', '--version'], check=True)
        subprocess.run(['npm', '--version'], check=True)
        logging.info("Node.js and npm are installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Node.js or npm is not installed: {str(e)}")
        raise AngularSetupError("Node.js or npm is not installed.") from e

def _create_angular_project(project_name: str):
    """Creates the Angular project structure using Angular CLI."""
    try:
        logging.info(f"Creating Angular project structure for: {project_name}")
        subprocess.run(['npx', '@angular/cli', 'new', project_name, '--skip-install'], check=True)
        logging.info(f"Angular project '{project_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create Angular project '{project_name}': {str(e)}")
        raise AngularSetupError(f"Failed to create Angular project '{project_name}'.") from e

def _render_angular_templates(details: dict):
    """Renders Angular-specific templates using the provided project details."""
    try:
        logging.info("Rendering Angular-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/angular/angular.json.j2',
            context=details,
            output_path=f"{details['project_name']}/angular.json"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/angular/src/index.html.j2',
            context=details,
            output_path=f"{details['project_name']}/src/index.html"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/angular/src/styles.css.j2',
            context=details,
            output_path=f"{details['project_name']}/src/styles.css"
        )
        logging.info("Angular-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Angular templates: {str(e)}")
        raise AngularSetupError(f"Failed to render Angular templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the Angular project."""
    try:
        logging.info("Creating Docker configuration for Angular project...")

        dockerfile_content = f"""
# Use the official Node.js image as the base image
FROM node:14

# Set the working directory
WORKDIR /app

# Copy package.json and install dependencies
COPY package.json /app/
RUN npm install

# Copy the rest of the application code
COPY . /app/

# Build the Angular app
RUN npm run build --prod

# Start the Angular app
CMD ["npm", "start"]
EXPOSE 4200
"""

        with open(f"{details['project_name']}/Dockerfile", 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")

        docker_compose_content = f"""
version: '3'
services:
  angular_app:
    build: .
    ports:
      - "4200:4200"
    volumes:
      - .:/app
    command: npm start
"""

        with open(f"{details['project_name']}/docker-compose.yml", 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise AngularSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the Angular setup
    details = {
        'project_name': 'myangularapp',
        'environment': 'development',
        'api_url': 'http://localhost:8000'
    }
    setup(details)
