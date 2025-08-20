# src/root_bricks/utils/env_setup.py

import os
import subprocess
import logging
import platform
from src.root_bricks.core.tech_stack.frontend import react, angular, vue, base
from src.root_bricks.core.tech_stack.backend import django, flask, express, spring, php
from src.root_bricks.core.tech_stack.database import postgresql, mysql, sqlite, mongodb
from src.root_bricks.core.tech_stack.database.postgresql import PostgreSQLSetupError
from src.root_bricks.core.tech_stack.database.mysql import MySQLSetupError
from src.root_bricks.core.tech_stack.database.mongodb import MongoDBSetupError
from src.root_bricks.core.tech_stack.database.sqlite import SQLiteSetupError

# Setup logging configuration
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("environment_setup.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

class EnvironmentSetupError(Exception):
    """Custom exception for environment setup errors."""
    pass

def setup_environment(details: dict) -> None:
    """
    Sets up the environment for the project based on the selected stack.
    
    Args:
        details (dict): A dictionary containing project details such as frontend, backend, and database.

    Raises:
        EnvironmentSetupError: If the setup process fails at any stage.
    """
    try:
        logging.info("Starting environment setup...")

        # Step 1: Create and activate a virtual environment
        project_name = details['project_name']
        env_name = os.path.join(project_name, '.venv')
        create_virtual_env(env_name)
        activate_virtual_env(env_name)

        # Step 2: Setup database
        setup_database(details)

        # Step 3: Setup frontend and backend environments
        if details['frontend'] != 'None':
            setup_frontend(details['frontend'], details)
        if details['backend'] != 'None':
            setup_backend(details['backend'], details)

        # Step 4: Check Docker installation
        check_docker_installed()

        # Step 5: Create a Dockerfile based on the stack
        create_dockerfile(details)

        logging.info("Environment setup completed successfully.")

    except (subprocess.CalledProcessError, EnvironmentSetupError) as e:
        logging.error(f"Environment setup failed: {e}")
        raise EnvironmentSetupError(f"Environment setup failed: {str(e)}") from e
    except Exception as e:
        logging.exception("An unexpected error occurred during environment setup.")
        raise EnvironmentSetupError("An unexpected error occurred during environment setup.") from e

def create_virtual_env(env_name='venv'):
    """Creates a virtual environment for the project."""
    command = ['python', '-m', 'venv', env_name] if platform.system() == 'Windows' else ['python3', '-m', 'venv', env_name]
    try:
        subprocess.run(command, check=True)
        logging.info(f"Virtual environment '{env_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create virtual environment: {str(e)}")
        raise EnvironmentSetupError("Failed to create virtual environment.") from e

def activate_virtual_env(env_name):
    """Activates the virtual environment."""
    activate_script = os.path.join(env_name, 'bin', 'activate') if platform.system() != 'Windows' else os.path.join(env_name, 'Scripts', 'activate')
    try:
        command = f"source {activate_script}" if platform.system() != 'Windows' else activate_script
        subprocess.run(command, shell=True, check=True, executable='/bin/bash' if platform.system() != 'Windows' else None)
        logging.info(f"Virtual environment '{env_name}' activated successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to activate virtual environment: {str(e)}")
        raise EnvironmentSetupError("Failed to activate virtual environment.") from e

def setup_database(details: dict):
    """Sets up the selected database by calling the appropriate module."""
    database = details['database']
    logging.info(f"Setting up database: {database}")
    try:
        if database == "PostgreSQL":
            postgresql.setup(details)
        elif database == "MySQL":
            mysql.setup(details)
        elif database == "SQLite":
            sqlite.setup(details)
        elif database == "MongoDB":
            mongodb.setup(details)
        else:
            logging.warning(f"Unknown database: {database}")
            raise EnvironmentSetupError(f"Unknown database: {database}")
    except (PostgreSQLSetupError, MySQLSetupError, SQLiteSetupError, MongoDBSetupError) as e:
        logging.error(str(e))
        raise EnvironmentSetupError(str(e)) from e
    except EnvironmentSetupError as e:
        logging.error(f"Failed to set up database {database}: {str(e)}")
        raise
    except Exception as e:
        logging.error(f"Unexpected error setting up database {database}: {str(e)}")
        raise EnvironmentSetupError(f"Failed to set up database {database}.") from e

def setup_frontend(frontend: str, details: dict):
    """Sets up the frontend environment."""
    logging.info(f"Setting up frontend: {frontend}")
    try:
        if frontend == "React":
            react.setup(details)  # Pass 'details' to setup function
        elif frontend == "Angular":
            angular.setup(details)
        elif frontend == "Vue":
            vue.setup(details)
        elif frontend == "Base":
            base.setup(details)
        else:
            logging.warning(f"Unknown frontend: {frontend}")
            raise EnvironmentSetupError(f"Unknown frontend: {frontend}")
    except Exception as e:
        logging.error(f"Failed to set up frontend {frontend}: {str(e)}")
        raise EnvironmentSetupError(f"Failed to set up frontend {frontend}.") from e

def setup_backend(backend: str, details: dict):
    """Sets up the backend environment."""
    logging.info(f"Setting up backend: {backend}")
    try:
        if backend == "Django":
            django.setup(details)
        elif backend == "Flask":
            flask.setup(details)
        elif backend == "Express":
            express.setup(details)
        elif backend == "Spring":
            spring.setup(details)
        elif backend == "PHP":
            php.setup(details)
        else:
            logging.warning(f"Unknown backend: {backend}")
            raise EnvironmentSetupError(f"Unknown backend: {backend}")
    except Exception as e:
        logging.error(f"Failed to set up backend {backend}: {str(e)}")
        raise EnvironmentSetupError(f"Failed to set up backend {backend}.") from e

def check_docker_installed():
    """Checks if Docker is installed, and provides guidance if not."""
    try:
        subprocess.run(['docker', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        logging.info("Docker is installed.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        logging.error("Docker is not installed. Please install Docker to proceed.")
        raise EnvironmentSetupError("Docker is not installed. Follow instructions at https://docs.docker.com/get-docker/ to install Docker on your system.")

def create_dockerfile(details: dict):
    """Creates a Dockerfile based on the selected frontend and backend technologies."""
    try:
        dockerfile_content = "FROM python:3.10-slim\n"
        if details['frontend'] != 'None':
            dockerfile_content += setup_frontend_docker(details['frontend'])
        if details['backend'] != 'None':
            dockerfile_content += setup_backend_docker(details['backend'])
        
        with open('Dockerfile', 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")
    except Exception as e:
        logging.error(f"Failed to create Dockerfile: {str(e)}")
        raise EnvironmentSetupError(f"Failed to create Dockerfile.") from e

def setup_frontend_docker(frontend: str) -> str:
    """Returns Dockerfile configuration for the frontend."""
    logging.info(f"Configuring Docker for frontend: {frontend}")
    if frontend == "React":
        return react.docker_configuration()
    elif frontend == "Angular":
        return angular.docker_configuration()
    elif frontend == "Vue":
        return vue.docker_configuration()
    elif frontend == "Base":
        return base.docker_configuration()
    else:
        logging.warning(f"Unknown frontend: {frontend}")
        raise EnvironmentSetupError(f"Unknown frontend: {frontend}")

def setup_backend_docker(backend: str) -> str:
    """Returns Dockerfile configuration for the backend."""
    logging.info(f"Configuring Docker for backend: {backend}")
    if backend == "Django":
        return django.docker_configuration()
    elif backend == "Flask":
        return flask.docker_configuration()
    elif backend == "Express":
        return express.docker_configuration()
    elif backend == "Spring":
        return spring.docker_configuration()
    elif backend == "PHP":
        return php.docker_configuration()
    else:
        logging.warning(f"Unknown backend: {backend}")
        raise EnvironmentSetupError(f"Unknown backend: {backend}")

if __name__ == "__main__":
    # Example usage
    details = {
        'project_name': 'hell',
        'frontend': 'React',
        'backend': 'Flask',
        'database': 'MySQL',
        'environment': 'development',
        'backend_language': 'python',  # Add the backend language
        'allowed_hosts': ['localhost', '127.0.0.1'],
    }
    setup_environment(details)
