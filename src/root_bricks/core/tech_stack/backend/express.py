# src/root_bricks/core/tech_stack/backend/express.py

import subprocess
import os
import logging
from src.root_bricks.utils.template_renderer import render_template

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

        # Step 1: Install Node.js and npm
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
    try:
        logging.info(f"Creating Express.js project: {project_name}")
        os.makedirs(project_name, exist_ok=True)
        os.chdir(project_name)
        subprocess.run(['npm', 'init', '-y'], check=True)
        subprocess.run(['npm', 'install', 'express'], check=True)
        logging.info(f"Express.js project '{project_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create Express.js project '{project_name}': {str(e)}")
        raise ExpressSetupError(f"Failed to create Express.js project '{project_name}'.") from e
    finally:
        os.chdir('..')

def _render_express_templates(details: dict):
    """Renders Express.js-specific templates using the provided project details."""
    try:
        logging.info("Rendering Express.js-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/app.js.j2',
            context=details,
            output_path=f"{details['project_name']}/app.js"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/config.js.j2',
            context=details,
            output_path=f"{details['project_name']}/config.js"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/routes.js.j2',
            context=details,
            output_path=f"{details['project_name']}/routes.js"
        )
        render_template(
            env=_get_jinja_env(),
            template_name='backend/express/package.json.j2',
            context=details,
            output_path=f"{details['project_name']}/package.json"
        )
        logging.info("Express.js-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Express.js templates: {str(e)}")
        raise ExpressSetupError(f"Failed to render Express.js templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the Express.js project."""
    try:
        logging.info("Creating Docker configuration for Express.js project...")

        dockerfile_content = f"""
# Use the official Node.js image.
# https://hub.docker.com/_/node
FROM node:16

# Create and change to the app directory.
WORKDIR /usr/src/app

# Copy application dependency manifests to the container image.
# A wildcard is used to ensure both package.json AND package-lock.json are copied.
# Copying this separately prevents re-running npm install on every code change.
COPY package*.json ./

# Install production dependencies.
RUN npm install --production

# Copy local code to the container image.
COPY . .

# Run the web service on container startup.
CMD [ "node", "app.js" ]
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
      - "3000:3000"
    environment:
      - NODE_ENV={details['environment']}
"""

        with open(f"{details['project_name']}/docker-compose.yml", 'w') as docker_compose:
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
