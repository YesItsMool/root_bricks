# src/root_bricks/core/tech_stack/frontend/react.py

import shutil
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

        # Step 2: Create the React project using create-react-app in the correct directory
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
    """Creates the React project structure using create-react-app inside the frontend directory."""
    try:
        frontend_dir = os.path.join(project_name, 'frontend')

        # Clean or use the existing frontend directory
        if os.path.exists(frontend_dir) and os.listdir(frontend_dir):
            logging.info(f"Cleaning existing React frontend directory: {frontend_dir}")
            shutil.rmtree(frontend_dir)
            os.makedirs(frontend_dir)

        logging.info(f"Creating React project structure in: {frontend_dir}")
        subprocess.run(['npx', 'create-react-app', frontend_dir], check=True)
        logging.info(f"React project created successfully in: {frontend_dir}.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create React project in '{frontend_dir}': {str(e)}")
        raise ReactSetupError(f"Failed to create React project in '{frontend_dir}'.") from e

def _render_react_templates(details: dict):
    """Renders React-specific templates using the provided project details."""
    try:
        logging.info("Rendering React-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='frontend/react/config.js.j2',
            context=details,
            output_path=os.path.join(details['project_name'], 'frontend', 'src', 'config.js')
        )
        logging.info("React-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render React templates: {str(e)}")
        raise ReactSetupError(f"Failed to render React templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker configuration for the React project."""
    try:
        logging.info("Creating Docker configuration for React project...")

        dockerfile_content = """
# Use the official Node.js image as the base image
FROM node:16

WORKDIR /app

COPY package.json /app/
RUN npm install

COPY . /app/

RUN npm run build

CMD ["npm", "start"]
EXPOSE 3000
"""

        frontend_dir = os.path.join(details['project_name'], 'frontend')
        dockerfile_path = os.path.join(frontend_dir, 'Dockerfile')
        with open(dockerfile_path, 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile for React frontend created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration for React: {str(e)}")
        raise ReactSetupError("Failed to create Docker configuration for React.") from e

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
