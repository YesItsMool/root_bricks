# src/root_bricks/core/tech_stack/backend/php.py

import os
import subprocess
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
    Sets up a PHP project structure and environment.

    Args:
        details (dict): A dictionary containing project details such as project name and environment.

    Raises:
        PHPSetupError: If the setup process fails.
    """
    try:
        logging.info(f"Starting PHP setup for project: {details['project_name']}")

        # Step 1: Check if PHP and Composer are installed
        _check_php_composer_installed()

        # Step 2: Create the PHP project structure
        _create_php_project(details['project_name'])

        # Step 3: Render PHP-specific templates
        _render_php_templates(details)

        # Step 4: Create Docker configuration files
        _create_docker_configuration(details)

        logging.info(
            f"PHP setup completed successfully for project: {details['project_name']}"
        )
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
        logging.error("PHP and/or Composer is not installed. Please install them to proceed.")
        raise PHPSetupError(
            "PHP and/or Composer is not installed. Follow instructions to install PHP and Composer on your system."
        ) from e
    except FileNotFoundError as e:
        logging.error(f"PHP or Composer command not found: {str(e)}")
        raise PHPSetupError("PHP or Composer is not found. Please install them.") from e

def _create_php_project(project_name: str):
    """Creates a very small PHP project with a hello world index file."""
    try:
        logging.info(f"Creating PHP project structure for: {project_name}")
        os.makedirs(project_name, exist_ok=True)
        index_path = os.path.join(project_name, 'index.php')
        with open(index_path, 'w') as f:
            f.write("<?php\n\necho 'Hello, World!';\n\n?>")
        logging.info(f"PHP project '{project_name}' created successfully.")
    except Exception as e:
        logging.error(f"Failed to create PHP project structure: {str(e)}")
        raise PHPSetupError("Failed to create PHP project structure.") from e

def _render_php_templates(details: dict):
    """Renders the main PHP template using the provided project details."""
    try:
        logging.info("Rendering PHP-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='backend/php/index.php.j2',
            context=details,
            output_path=os.path.join(details['project_name'], 'index.php')
        )
        logging.info("PHP-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render PHP templates: {str(e)}")
        raise PHPSetupError("Failed to render PHP templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the PHP project."""
    try:
        logging.info("Creating Docker configuration for PHP project...")
        project_dir = details['project_name']

        dockerfile_content = """
FROM php:8.1-cli
WORKDIR /app
COPY . /app
CMD [\"php\", \"-S\", \"0.0.0.0:8000\", \"index.php\"]
EXPOSE 8000
"""

        docker_compose_content = """
version: '3'
services:
  php:
    build: .
    ports:
      - '8000:8000'
"""

        with open(os.path.join(project_dir, 'Dockerfile'), 'w') as f:
            f.write(dockerfile_content)
        with open(os.path.join(project_dir, 'docker-compose.yml'), 'w') as f:
            f.write(docker_compose_content)
        logging.info("Docker configuration for PHP project created successfully.")
    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise PHPSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../templates'))
    env = Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )
    logging.info("Jinja2 environment configured successfully.")
    return env

if __name__ == "__main__":
    # Example usage for testing the PHP setup
    details = {
        'project_name': 'myphpapp',
        'environment': 'development'
    }
    setup(details)
