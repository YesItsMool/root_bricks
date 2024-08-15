import os
import subprocess
import logging
import platform
from src.root_bricks.core.tech_stack.frontend import react, angular, vue, base
from src.root_bricks.core.tech_stack.backend import django, flask, express, spring, php
from src.root_bricks.core.tech_stack.database import postgresql, mysql, sqlite, mongodb

# Setup logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def setup_environment(details: dict) -> None:
    """Sets up the environment for the project based on the selected stack."""
    try:
        logging.info("Starting environment setup...")
        create_virtual_env('.venv')
        setup_database(details['database'])
        if details['frontend'] != 'None':
            setup_frontend(details['frontend'])
        if details['backend'] != 'None':
            setup_backend(details['backend'])
        check_docker_installed()
        create_dockerfile(details)
        logging.info("Environment setup completed successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Subprocess error during environment setup: {e.stderr}")
        raise RuntimeError(f"Environment setup failed: {str(e)}")
    except Exception as e:
        logging.error(f"Unexpected error during environment setup: {str(e)}")
        raise

def create_virtual_env(env_name='venv'):
    """Creates a virtual environment for the project."""
    command = ['python', '-m', 'venv', env_name] if platform.system() == 'Windows' else ['python3', '-m', 'venv', env_name]
    try:
        subprocess.run(command, check=True)
        activate_virtual_env(env_name)
        logging.info(f"Virtual environment '{env_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create virtual environment: {str(e)}")
        raise

def activate_virtual_env(env_name='venv'):
    """Activates the virtual environment."""
    activate_script = os.path.join(env_name, 'Scripts', 'activate') if platform.system() == 'Windows' else os.path.join(env_name, 'bin', 'activate')
    try:
        subprocess.run([activate_script], shell=True, check=True)
        logging.info(f"Virtual environment '{env_name}' activated successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to activate virtual environment: {str(e)}")
        raise

def setup_database(database: str):
    """Sets up the selected database by calling the appropriate module."""
    logging.info(f"Setting up database: {database}")
    try:
        if database == "PostgreSQL":
            postgresql.setup()
        elif database == "MySQL":
            mysql.setup()
        elif database == "SQLite":
            sqlite.setup()
        elif database == "MongoDB":
            mongodb.setup()
        else:
            logging.warning(f"Unknown database: {database}")
    except Exception as e:
        logging.error(f"Failed to set up database {database}: {str(e)}")
        raise

def setup_frontend(frontend: str):
    """Sets up the frontend environment."""
    logging.info(f"Setting up frontend: {frontend}")
    try:
        if frontend == "React":
            react.setup()
        elif frontend == "Angular":
            angular.setup()
        elif frontend == "Vue":
            vue.setup()
        elif frontend == "Base":
            base.setup()
        else:
            logging.warning(f"Unknown frontend: {frontend}")
    except Exception as e:
        logging.error(f"Failed to set up frontend {frontend}: {str(e)}")
        raise

def setup_backend(backend: str):
    """Sets up the backend environment."""
    logging.info(f"Setting up backend: {backend}")
    try:
        if backend == "Django":
            django.setup()
        elif backend == "Flask":
            flask.setup()
        elif backend == "Express":
            express.setup()
        elif backend == "Spring":
            spring.setup()
        elif backend == "PHP":
            php.setup()
        else:
            logging.warning(f"Unknown backend: {backend}")
    except Exception as e:
        logging.error(f"Failed to set up backend {backend}: {str(e)}")
        raise

def check_docker_installed():
    """Checks if Docker is installed, and provides guidance if not."""
    try:
        subprocess.run(['docker', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        logging.info("Docker is installed.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        logging.error("Docker is not installed. Please install Docker to proceed.")
        raise EnvironmentError("Docker is not installed. Follow instructions at https://docs.docker.com/get-docker/ to install Docker on your system.")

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
        raise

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
        return ""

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
        return ""

if __name__ == "__main__":
    # Example usage
    details = {
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL'
    }
    setup_environment(details)
