# src/root_bricks/core/tech_stack/frontend/vue.py

import subprocess
import os
import logging
from src.root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("vue_setup.log"),
        logging.StreamHandler()
    ]
)

class VueSetupError(Exception):
    """Custom exception for errors during Vue setup."""
    pass

def setup(details: dict):
    """
    Sets up a Vue.js project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name and environment.

    Raises:
        VueSetupError: If the Vue.js setup process fails.
    """
    try:
        logging.info(f"Starting Vue.js setup for project: {details['project_name']}")

        # Step 1: Check if Node.js and npm are installed
        _check_required_tools()

        # Step 2: Create the Vue.js project using Vue CLI
        _create_vue_project(details['project_name'])

        # Step 3: Render Vue.js-specific templates
        _render_vue_templates(details)

        # Step 4: Create Docker configuration for Vue.js
        _create_docker_configuration(details)

        logging.info(f"Vue.js setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up Vue.js: {str(e)}")
        raise VueSetupError(f"Failed to set up Vue.js: {str(e)}") from e

def _check_required_tools():
    """Checks if Node.js and npm are installed."""
    try:
        logging.info("Checking if Node.js and npm are installed...")
        subprocess.run(['node', '--version'], check=True)
        subprocess.run(['npm', '--version'], check=True)
        logging.info("Node.js and npm are installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Node.js or npm is not installed: {str(e)}")
        raise VueSetupError("Node.js or npm is not installed.") from e

def _create_vue_project(project_name: str):
    """Creates the Vue.js project structure using Vue CLI."""
    try:
        logging.info(f"Creating Vue.js project structure for: {project_name}")
        subprocess.run(['npx', '@vue/cli', 'create', project_name, '--default'], check=True)
        logging.info(f"Vue.js project '{project_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create Vue.js project '{project_name}': {str(e)}")
        raise VueSetupError(f"Failed to create Vue.js project '{project_name}'.") from e

def _render_vue_templates(details: dict):
    """Renders Vue.js-specific templates using the provided project details."""
    try:
        logging.info("Rendering Vue.js-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/vue/vue.config.js.j2',
            context=details,
            output_path=f"{details['project_name']}/vue.config.js"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/vue/src/main.js.j2',
            context=details,
            output_path=f"{details['project_name']}/src/main.js"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/vue/src/App.vue.j2',
            context=details,
            output_path=f"{details['project_name']}/src/App.vue"
        )
        logging.info("Vue.js-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Vue.js templates: {str(e)}")
        raise VueSetupError(f"Failed to render Vue.js templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the Vue.js project."""
    try:
        logging.info("Creating Docker configuration for Vue.js project...")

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

# Build the Vue.js app
RUN npm run build

# Serve the Vue.js app
CMD ["npm", "run", "serve"]
EXPOSE 8080
"""

        with open(f"{details['project_name']}/Dockerfile", 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")

        docker_compose_content = f"""
version: '3'
services:
  vue_app:
    build: .
    ports:
      - "8080:8080"
    volumes:
      - .:/app
    command: npm run serve
"""

        with open(f"{details['project_name']}/docker-compose.yml", 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise VueSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the Vue.js setup
    details = {
        'project_name': 'myvueapp',
        'environment': 'development',
        'api_url': 'http://localhost:8000'
    }
    setup(details)
