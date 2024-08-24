# src/root_bricks/core/tech_stack/backend/php.py

import subprocess
import os
import logging
from src.root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("php_setup.log"),
        logging.StreamHandler()
    ]
)

class PHPSetupError(Exception):
    """Custom exception for errors during PHP setup."""
    pass

def setup(details: dict):
    """
    Sets up a PHP project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name, environment, and others.

    Raises:
        PHPSetupError: If the PHP setup process fails.
    """
    try:
        logging.info(f"Starting PHP setup for project: {details['project_name']}")

        # Step 1: Check if PHP and Composer are installed
        _check_php_composer_installed()

        # Step 2: Create the PHP project structure
        _create_php_project(details['project_name'])

        # Step 3: Render PHP-specific templates
        _render_php_templates(details)

        # Step 4: Create Docker configuration for PHP
        _create_docker_configuration(details)

        logging.info(f"PHP setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up PHP: {str(e)}")
        raise PHPSetupError(f"Failed to set up PHP: {str(e)}") from e

def _check_php_composer_installed():
    """Checks if PHP and Composer are installed."""
    try:
        logging.info("Checking if PHP and Composer are installed...")
        subprocess.run(['php', '--version'], check=True)
        subprocess.run(['composer', '--version'], check=True)
        logging.info("PHP and Composer are installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"PHP or Composer is not installed: {str(e)}")
        raise PHPSetupError("PHP or Composer is not installed.") from e

def _create_php_project(project_name: str):
    """Creates the PHP project structure."""
    try:
        logging.info(f"Creating PHP project structure for: {project_name}")
        os.makedirs(project_name, exist_ok=True)
        index_php_path = os.path.join(project_name, 'index.php')
        with open(index_php_path, 'w') as f:
            f.write("<?php\n\necho 'Hello, World!';\n\n?>")
        logging.info(f"Created index.php at {index_php_path}")
    except OSError as e:
        logging.error(f"Failed to create PHP project structure '{project_name}': {str(e)}")
        raise PHPSetupError(f"Failed to create PHP project structure '{project_name}'.") from e

def _render_php_templates(details: dict):
    """Renders PHP-specific templates using the provided project details."""
    try:
        logging.info("Rendering PHP-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='backend/php/index.php.j2',
            context=details,
            output_path=f"{details['project_name']}/index.php"
        )
        logging.info("PHP-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render PHP templates: {str(e)}")
        raise PHPSetupError(f"Failed to render PHP templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the PHP project."""
    try:
        logging.info("Creating Docker configuration for PHP project...")

        dockerfile_content = f"""
# Use the official PHP image with Apache
FROM php:8.1-apache

# Copy the local code to the container
COPY . /var/www/html/

# Expose port 80 to the world outside this container
EXPOSE 80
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
      - "80:80"
    volumes:
      - .:/var/www/html
"""

        with open(f"{details['project_name']}/docker-compose.yml", 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise PHPSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the PHP setup
    details = {
        'project_name': 'myphpapp',
        'environment': 'development',
        'secret_key': 'supersecretkey'
    }
    setup(details)
