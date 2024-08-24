# src/root_bricks/core/tech_stack/frontend/react.py

import subprocess
import os
import logging
from src.root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("react_setup.log"),
        logging.StreamHandler()
    ]
)

class ReactSetupError(Exception):
    """Custom exception for errors during React setup."""
    pass

def setup(details: dict):
    """
    Sets up a React project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name and environment.

    Raises:
        ReactSetupError: If the React setup process fails.
    """
    try:
        logging.info(f"Starting React setup for project: {details['project_name']}")

        # Step 1: Check if Node.js and npm are installed
        _check_required_tools()

        # Step 2: Create the React project using create-react-app
        _create_react_project(details['project_name'])

        # Step 3: Render React-specific templates
        _render_react_templates(details)

        # Step 4: Create Docker configuration for React
        _create_docker_configuration(details)

        logging.info(f"React setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up React: {str(e)}")
        raise ReactSetupError(f"Failed to set up React: {str(e)}") from e

def _check_required_tools():
    """Checks if Node.js and npm are installed."""
    try:
        logging.info("Checking if Node.js and npm are installed...")
        subprocess.run(['node', '--version'], check=True)
        subprocess.run(['npm', '--version'], check=True)
        logging.info("Node.js and npm are installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Node.js or npm is not installed: {str(e)}")
        raise ReactSetupError("Node.js or npm is not installed.") from e

def _create_react_project(project_name: str):
    """Creates the React project structure using create-react-app."""
    try:
        logging.info(f"Creating React project structure for: {project_name}")
        subprocess.run(['npx', 'create-react-app', project_name], check=True)
        logging.info(f"React project '{project_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create React project '{project_name}': {str(e)}")
        raise ReactSetupError(f"Failed to create React project '{project_name}'.") from e

def _render_react_templates(details: dict):
    """Renders React-specific templates using the provided project details."""
    try:
        logging.info("Rendering React-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/react/config.js.j2',
            context=details,
            output_path=f"{details['project_name']}/src/config.js"
        )
        logging.info("React-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render React templates: {str(e)}")
        raise ReactSetupError(f"Failed to render React templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the React project."""
    try:
        logging.info("Creating Docker configuration for React project...")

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

# Build the React app
RUN npm run build

# Start the React app
CMD ["npm", "start"]
EXPOSE 3000
"""

        with open(f"{details['project_name']}/Dockerfile", 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")

        docker_compose_content = f"""
version: '3'
services:
  react_app:
    build: .
    ports:
      - "3000:3000"
    volumes:
      - .:/app
    command: npm start
"""

        with open(f"{details['project_name']}/docker-compose.yml", 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise ReactSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the React setup
    details = {
        'project_name': 'myreactapp',
        'environment': 'development',
        'api_url': 'http://localhost:8000'
    }
    setup(details)
