import subprocess
import os
import logging
from root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("express_setup.log"),
        logging.StreamHandler()
    ]
)

class ExpressSetupError(Exception):
    """Custom exception for errors during Express.js setup."""
    pass

def setup(details: dict):
    """
    Sets up an Express.js project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name, environment, and others.

    Raises:
        ExpressSetupError: If the Express.js setup process fails.
    """
    try:
        logging.info(f"Starting Express.js setup for project: {details['project_name']}")

        # Step 1: Check if Node.js and npm are installed
        _check_node_npm_installed()

        # Step 2: Create the Express.js project
        _create_express_project(details['project_name'])

        # Step 3: Render Express.js-specific templates
        _render_express_templates(details)

        # Step 4: Create Docker configuration for Express.js
        _create_docker_configuration(details)

        logging.info(f"Express.js setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up Express.js: {str(e)}")
        raise ExpressSetupError(f"Failed to set up Express.js: {str(e)}") from e

def _check_node_npm_installed():
    """Checks if Node.js and npm are installed."""
    try:
        logging.info("Checking if Node.js and npm are installed...")
        subprocess.run(['node', '--version'], check=True)
        subprocess.run(['npm', '--version'], check=True)
        logging.info("Node.js and npm are installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Node.js or npm is not installed: {str(e)}")
        raise ExpressSetupError("Node.js or npm is not installed.") from e

def _create_express_project(project_name: str):
    """Creates a new Express.js project using npm."""
    original_dir = os.getcwd()
    try:
        logging.info(f"Creating Express.js project: {project_name}")
        project_path = os.path.join(original_dir, project_name, 'backend')
        os.makedirs(project_path, exist_ok=True)

        # Change to the project directory
        os.chdir(project_path)

        # Initialize npm project and install Express
        subprocess.run(['npm', 'init', '-y'], check=True)
        subprocess.run(['npm', 'install', 'express'], check=True)

        logging.info(f"Express.js project '{project_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create Express.js project '{project_name}': {str(e)}")
        raise ExpressSetupError(f"Failed to create Express.js project '{project_name}'.") from e
    finally:
        # Ensure we return to the original directory regardless of success or failure
        os.chdir(original_dir)

def _render_express_templates(details: dict):
    """Renders Express.js-specific templates using the provided project details."""
    try:
        logging.info("Rendering Express.js-specific templates...")
        backend_dir = os.path.join(details['project_name'], 'backend')
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/app.js.j2',
            context=details,
            output_path=os.path.join(backend_dir, 'app.js')
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/config.js.j2',
            context=details,
            output_path=os.path.join(backend_dir, 'config.js')
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/routes.js.j2',
            context=details,
            output_path=os.path.join(backend_dir, 'routes.js')
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/package.json.j2',
            context=details,
            output_path=os.path.join(backend_dir, 'package.json')
        )
        logging.info("Express.js-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Express.js templates: {str(e)}")
        raise ExpressSetupError(f"Failed to render Express.js templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the Express.js project."""
    try:
        logging.info("Creating Docker configuration for Express.js project...")
        backend_dir = os.path.join(details['project_name'], 'backend')

        dockerfile_content = """
# Use the official Node.js image.
FROM node:16

# Create and change to the app directory.
WORKDIR /usr/src/app

# Copy application dependency manifests to the container image.
COPY package*.json ./

# Install production dependencies.
RUN npm install --production

# Copy local code to the container image.
COPY . .

# Run the web service on container startup.
CMD ["node", "app.js"]
EXPOSE 3000
"""

        os.makedirs(backend_dir, exist_ok=True)
        dockerfile_path = os.path.join(backend_dir, 'Dockerfile')
        with open(dockerfile_path, 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")

        docker_compose_content = f"""
version: '3'
services:
  web:
    build: .
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV={details['environment']}
"""

        docker_compose_path = os.path.join(backend_dir, 'docker-compose.yml')
        with open(docker_compose_path, 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise ExpressSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the Express.js setup
    details = {
        'project_name': 'myexpressapp',
        'environment': 'development',
        'secret_key': 'supersecretkey'
    }
    setup(details)
