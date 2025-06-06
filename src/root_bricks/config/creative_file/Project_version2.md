structure
.
├── .travis.yml
├── HISTORY.rst
├── requirements_dev.txt
├── tox.ini
├── README.rst
├── .github
│   └── ISSUE_TEMPLATE.md
├── docs
│   ├── installation.rst
│   ├── make.bat
│   ├── Makefile
│   ├── authors.rst
│   ├── conf.py
│   ├── usage.rst
│   ├── history.rst
│   ├── index.rst
│   ├── readme.rst
│   └── contributing.rst
├── AUTHORS.rst
├── .gitignore
├── .editorconfig
├── pyproject.toml
├── Makefile
├── .pytest_cache
│   ├── .gitignore
│   ├── v
│   │   └── cache
│   │       ├── stepwise
│   │       ├── lastfailed
│   │       └── nodeids
│   └── CACHEDIR.TAG
├── MANIFEST.in
├── ruff.toml
├── show_tree.sh
├── project_setup.log
├── src
│   ├── root_bricks
│   │   ├── utils
│   │   │   ├── logger.py
│   │   │   ├── template_renderer.py
│   │   │   ├── file_ops.py
│   │   │   ├── env_setup.py
│   │   │   ├── __init__.py
│   │   │   └── error_handler.py
│   │   ├── cli
│   │   │   ├── interactive.py
│   │   │   ├── commands.py
│   │   │   ├── __init__.py
│   │   └── cli.py
│   ├── templates
│   │   ├── database
│   │   │   ├── sqlite
│   │   │   │   └── config.py.j2
│   │   │   ├── postgresql
│   │   │   │   └── config.py.j2
│   │   │   ├── mysql
│   │   │   │   └── config.py.j2
│   │   │   ├── mongodb
│   │   │   │   ├── connection.js.j2
│   │   │   │   └── config.py.j2
│   │   ├── frontend
│   │   │   ├── vue
│   │   │   │   ├── vue.config.js.j2
│   │   │   │   ├── index.html.j2
│   │   │   │   ├── main.js.j2
│   │   │   │   └── App.vue.j2
│   │   │   ├── angular
│   │   │   │   ├── angular.json.j2
│   │   │   │   ├── styles.css.j2
│   │   │   │   ├── main.ts.j2
│   │   │   │   └── index.html.j2
│   │   │   └── react
│   │   │       ├── config.js.j2
│   │   │       ├── index.html.j2
│   │   │   ├── config.js.j2
│   │   │   └── index.html.j2
│   │   ├── backend
│   │   │   ├── express
│   │   │   │   ├── package.json.j2
│   │   │   │   ├── config.js.j2
│   │   │   │   ├── routes.js.j2
│   │   │   │   └── app.js.j2
│   │   │   ├── php
│   │   │   ├── config.py.j2
│   │   │   ├── app.py.j2
│   │   │   ├── django
│   │   │   │   ├── settings.py.j2
│   │   │   │   └── urls.py.j2
│   │   │   ├── flask
│   │   │   │   ├── requirements.txt.j2
│   │   │   │   ├── run.py.j2
│   │   │   │   ├── config.py.j2
│   │   │   │   └── app.py.j2
│   │   ├── common
│   │   │   ├── README.md.j2
│   │   │   └── .gitignore.j2
│   ├── core
│   │   ├── tech_stack
│   │   │   ├── database
│   │   │   │   ├── postgresql.py
│   │   │   │   ├── mysql.py
│   │   │   │   ├── sqlite.py
│   │   │   │   └── mongodb.py
│   │   │   ├── frontend
│   │   │   │   ├── vue.py
│   │   │   │   ├── angular.py
│   │   │   │   ├── base.py
│   │   │   │   └── react.py
│   │   │   ├── backend
│   │   │   │   ├── express.py
│   │   │   │   ├── flask.py
│   │   │   │   ├── django.py
│   │   │   │   ├── php.py
│   │   │   │   └── spring.py
│   │   ├── stack_selection.py
│   │   ├── __init__.py
│   │   ├── project_generator.py
│   │   └── __init__.py
│   ├── config
│   │   ├── global_config.py
│   │   ├── Flask.md
│   │   ├── django.md
│   │   ├── creative_file
│   │   │   ├── Project_version2.md
│   │   │   ├── ProjectWorking.md
│   │   ├── datascience.md
│   │   ├── __init__.py
│   │   ├── user_config.py
│   │   ├── spring.md
│   │   ├── mern.md
│   │   ├── dbconfig.md
│   │   ├── php.md
│   │   ├── db_config.py
│   └── root_bricks.py
├── LICENSE
├── CODE_OF_CONDUCT.rst
├── CONTRIBUTING.rst
├── tests
│   ├── test_postgresql_setup.py
│   ├── test_angular_setup.py
│   ├── test_django_setup.py
│   ├── test_file_ops.py
│   ├── test_express_setup.py
│   ├── test_interactive.py
│   ├── conftest.py
│   ├── test_react_setup.py
│   ├── test_vue_setup.py
│   ├── test_flask_setup.py
│   ├── test_root_bricks.py
│   ├── test_commands.py
│   ├── test_integration.py
│   ├── test_project_generator.py
│   ├── test_sqlite_setup.py
│   ├── __init__.py
│   ├── test_mysql_setup.py
│   ├── test_template_renderer.py
│   ├── test_mongodb_setup.py
│   └── test_env_setup.py
├── project_generation.log
└── README.md


Based on this shell code 
#!/bin/bash

# Function to display the project structure
function show_project_structure() {
    # Use 'find' to list files and directories excluding 'venv', '.git', and '__pycache__'
    find . -path ./venv -prune -o -path ./.git -prune -o -path ./__pycache__ -prune -o -name '__pycache__' -prune -o -print | sed -e 's;[^/]*/;|____;g;s;____|; |;g'
}

# Call the function
show_project_structure

========================================================================
now here are entire content of code 
========================================================================


interactive.py


import logging
from src.root_bricks.core.project_generator import generate_project

# Setup logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def interactive_setup():
    """Guides the user through an interactive project setup."""
    logging.info("Starting interactive setup...")
    
    project_name = input("Enter the project name: ")
    
    frontend_choices = ['React', 'Angular', 'Vue', 'Base']
    backend_choices = ['Django', 'Flask', 'Express', 'Spring', 'PHP']
    database_choices = ['PostgreSQL', 'MySQL', 'SQLite', 'MongoDB']
    environment_choices = ['development', 'production']

    print("\nFrontend Options:")
    for idx, choice in enumerate(frontend_choices, start=1):
        print(f"{idx}. {choice}")
    frontend_choice = frontend_choices[int(input("Select frontend (1-4): ")) - 1]

    print("\nBackend Options:")
    for idx, choice in enumerate(backend_choices, start=1):
        print(f"{idx}. {choice}")
    backend_choice = backend_choices[int(input("Select backend (1-5): ")) - 1]

    print("\nDatabase Options:")
    for idx, choice in enumerate(database_choices, start=1):
        print(f"{idx}. {choice}")
    database_choice = database_choices[int(input("Select database (1-4): ")) - 1]

    print("\nEnvironment Options:")
    for idx, choice in enumerate(environment_choices, start=1):
        print(f"{idx}. {choice}")
    environment_choice = environment_choices[int(input("Select environment (1-2): ")) - 1]

    details = {
        'project_name': project_name,
        'frontend': frontend_choice,
        'backend': backend_choice,
        'database': database_choice,
        'environment': environment_choice
    }

    generate_project(details)

if __name__ == "__main__":
    interactive_setup()


commands.py


import argparse
import logging
from src.root_bricks.core.project_generator import generate_project
# Setup logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    parser = argparse.ArgumentParser(description="Generate a full-stack project.")
    
    parser.add_argument('--project_name', type=str, required=True, help="Name of the project")
    parser.add_argument('--frontend', type=str, choices=['React', 'Angular', 'Vue', 'Base'], default='None', help="Frontend technology")
    parser.add_argument('--backend', type=str, choices=['Django', 'Flask', 'Express', 'Spring', 'PHP'], default='None', help="Backend technology")
    parser.add_argument('--database', type=str, choices=['PostgreSQL', 'MySQL', 'SQLite', 'MongoDB'], default='None', help="Database technology")
    parser.add_argument('--environment', type=str, choices=['development', 'production'], default='development', help="Environment type")

    args = parser.parse_args()
    
    details = {
        'project_name': args.project_name,
        'frontend': args.frontend,
        'backend': args.backend,
        'database': args.database,
        'environment': args.environment
    }
    
    generate_project(details)

if __name__ == "__main__":
    main()


env_setup.py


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


file_ops.py


import os
import shutil
import logging

# Setup logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def create_project_structure(details: dict):
    """
    Creates the base project directory structure based on the selected frontend, backend, and database technologies.
    
    Args:
        details (dict): A dictionary containing project details such as type, frontend, backend, and database.
    """
    logging.info("Starting project structure creation...")
    
    try:
        base_directories = []

        # Create frontend structure
        if details['frontend'] != 'None':
            base_directories.append('frontend')
            create_frontend_structure(details['frontend'])

        # Create backend structure
        if details['backend'] != 'None':
            base_directories.append('backend')
            create_backend_structure(details['backend'], details['project_name'])

        # Create database configuration
        if details['database'] != 'None':
            base_directories.append('backend')
            create_database_structure(details['database'])

        # Create base directories
        for directory in base_directories:
            os.makedirs(directory, exist_ok=True)
            logging.info(f"Created directory: {directory}")
        
        logging.info("Project structure creation completed successfully.")
    except Exception as e:
        logging.error(f"Error during project structure creation: {str(e)}")
        raise

def create_frontend_structure(frontend: str):
    """
    Creates the directory structure for the selected frontend technology.

    Args:
        frontend (str): The selected frontend technology.
    """
    if frontend == 'React':
        os.makedirs(os.path.join('frontend', 'src'), exist_ok=True)
        os.makedirs(os.path.join('frontend', 'public'), exist_ok=True)
        logging.info("Created React project structure.")

    elif frontend == 'Angular':
        os.makedirs(os.path.join('frontend', 'src', 'app'), exist_ok=True)
        os.makedirs(os.path.join('frontend', 'src', 'environments'), exist_ok=True)
        logging.info("Created Angular project structure.")

    elif frontend == 'Vue':
        os.makedirs(os.path.join('frontend', 'src'), exist_ok=True)
        os.makedirs(os.path.join('frontend', 'public'), exist_ok=True)
        logging.info("Created Vue project structure.")
    
    elif frontend == 'Base':
        os.makedirs('frontend', exist_ok=True)
        logging.info("Created Base frontend structure.")
    
    else:
        logging.warning(f"Unknown frontend: {frontend}")

def create_backend_structure(backend: str, project_name: str):
    """
    Creates the directory structure for the selected backend technology.

    Args:
        backend (str): The selected backend technology.
        project_name (str): The project name, used for creating Django-specific directories.
    """
    if backend == 'Django':
        os.makedirs(os.path.join('backend', project_name), exist_ok=True)
        os.makedirs(os.path.join('backend', 'templates'), exist_ok=True)
        os.makedirs(os.path.join('backend', 'static'), exist_ok=True)
        logging.info("Created Django project structure.")
    
    elif backend == 'Flask':
        os.makedirs(os.path.join('backend', 'app'), exist_ok=True)
        os.makedirs(os.path.join('backend', 'templates'), exist_ok=True)
        os.makedirs(os.path.join('backend', 'static'), exist_ok=True)
        logging.info("Created Flask project structure.")
    
    elif backend == 'Express':
        os.makedirs(os.path.join('backend', 'routes'), exist_ok=True)
        os.makedirs(os.path.join('backend', 'models'), exist_ok=True)
        os.makedirs(os.path.join('backend', 'controllers'), exist_ok=True)
        logging.info("Created Express project structure.")
    
    elif backend == 'Spring':
        os.makedirs(os.path.join('backend', 'src', 'main', 'java'), exist_ok=True)
        os.makedirs(os.path.join('backend', 'src', 'main', 'resources'), exist_ok=True)
        logging.info("Created Spring Boot project structure.")
    
    elif backend == 'PHP':
        os.makedirs(os.path.join('backend', 'src'), exist_ok=True)
        os.makedirs(os.path.join('backend', 'public'), exist_ok=True)
        logging.info("Created PHP project structure.")
    
    else:
        logging.warning(f"Unknown backend: {backend}")

def create_database_structure(database: str):
    """
    Sets up the database configuration file within the backend directory.

    Args:
        database (str): The selected database technology.
    """
    logging.info(f"Setting up database configuration for {database}...")
    
    try:
        if database == "PostgreSQL":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# PostgreSQL configuration\n")
            logging.info("Created PostgreSQL database configuration.")
        
        elif database == "MySQL":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# MySQL configuration\n")
            logging.info("Created MySQL database configuration.")
        
        elif database == "SQLite":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# SQLite configuration\n")
            logging.info("Created SQLite database configuration.")
        
        elif database == "MongoDB":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# MongoDB configuration\n")
            with open(os.path.join('backend', 'connection.js'), 'w') as connection_file:
                connection_file.write("// MongoDB connection script\n")
            logging.info("Created MongoDB database configuration.")
        
        else:
            logging.warning(f"Unknown database: {database}")
    except Exception as e:
        logging.error(f"Failed to set up database configuration for {database}: {str(e)}")
        raise

def link_frontend_backend(frontend: str, backend: str):
    """
    Links the frontend and backend directories in a meaningful way, depending on the chosen technologies.
    
    Args:
        frontend (str): The selected frontend technology.
        backend (str): The selected backend technology.
    """
    logging.info(f"Linking frontend '{frontend}' with backend '{backend}'...")
    
    try:
        if frontend.lower() == 'react' and backend.lower() == 'django':
            react_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(react_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:8000";\n')
            logging.info("Linked React frontend with Django backend.")
        
        elif frontend.lower() == 'angular' and backend.lower() == 'flask':
            angular_config_path = os.path.join('frontend', 'src', 'environments', 'environment.ts')
            with open(angular_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:5000";\n')
            logging.info("Linked Angular frontend with Flask backend.")
        
        elif frontend.lower() == 'vue' and backend.lower() == 'express':
            vue_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(vue_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:3000";\n')
            logging.info("Linked Vue frontend with Express backend.")

        # Linking Vue with Django
        elif frontend.lower() == 'vue' and backend.lower() == 'django':
            vue_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(vue_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:8000";\n')
            logging.info("Linked Vue frontend with Django backend.")
        
        # Linking React with Flask
        elif frontend.lower() == 'react' and backend.lower() == 'flask':
            react_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(react_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:5000";\n')
            logging.info("Linked React frontend with Flask backend.")
        
        # Linking Angular with Express
        elif frontend.lower() == 'angular' and backend.lower() == 'express':
            angular_config_path = os.path.join('frontend', 'src', 'environments', 'environment.ts')
            with open(angular_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:3000";\n')
            logging.info("Linked Angular frontend with Express backend.")
        
        # Linking Base with Django
        elif frontend.lower() == 'base' and backend.lower() == 'django':
            logging.info("No special linking required for Base frontend with Django backend.")
        
        # Linking Base with Flask
        elif frontend.lower() == 'base' and backend.lower() == 'flask':
            logging.info("No special linking required for Base frontend with Flask backend.")
        
        # Linking Base with Express
        elif frontend.lower() == 'base' and backend.lower() == 'express':
            logging.info("No special linking required for Base frontend with Express backend.")
        
        # Linking Base with Spring Boot
        elif frontend.lower() == 'base' and backend.lower() == 'spring':
            logging.info("No special linking required for Base frontend with Spring backend.")
        
        # Linking Base with PHP
        elif frontend.lower() == 'base' and backend.lower() == 'php':
            logging.info("No special linking required for Base frontend with PHP backend.")

        # Add more combinations as needed
        else:
            logging.warning(f"Linking for {frontend} frontend with {backend} backend is not implemented.")
    
    except Exception as e:
        logging.error(f"Failed to link frontend '{frontend}' with backend '{backend}': {str(e)}")
        raise

# Utility functions
def safe_copy_file(src, dest):
    """Safely copies a file to a destination, checking if the destination already exists."""
    try:
        if os.path.exists(dest):
            shutil.move(dest, dest + '.backup')
            logging.info(f"Backup of {dest} created.")
        shutil.copy2(src, dest)
        logging.info(f"Copied file from {src} to {dest}.")
    except Exception as e:
        logging.error(f"Failed to copy file from {src} to {dest}: {str(e)}")
        raise

def safe_move_directory(src, dest):
    """Safely moves a directory to a destination."""
    try:
        if os.path.exists(dest):
            shutil.move(dest, dest + '.backup')
            logging.info(f"Backup of {dest} directory created.")
        shutil.move(src, dest)
        logging.info(f"Moved directory from {src} to {dest}.")
    except Exception as e:
        logging.error(f"Failed to move directory from {src} to {dest}: {str(e)}")
        raise

def delete_directory(directory: str):
    """Deletes a directory safely."""
    try:
        if os.path.exists(directory):
            shutil.rmtree(directory)
            logging.info(f"Deleted directory: {directory}")
    except Exception as e:
        logging.error(f"Failed to delete directory {directory}: {str(e)}")
        raise

if __name__ == "__main__":
    # Example usage of the file operations
    details = {
        'project_name': 'MyProject',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL'
    }
    create_project_structure(details)
    link_frontend_backend(details['frontend'], details['backend'])


template_renderer.py


import os
import logging
from jinja2 import Environment, FileSystemLoader, select_autoescape

# Setup logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def render_project_templates(details: dict):
    """Renders project templates based on the selected technologies."""
    logging.info("Starting template rendering...")
    
    # Define the template directory path
    template_dir = os.path.join(os.path.dirname(__file__), '../../templates')
    
    # Initialize the Jinja2 environment
    env = Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=select_autoescape(['html', 'xml'])
    )
    
    # Render common files
    render_template(env, 'common/README.md.j2', details, 'README.md')
    render_template(env, 'common/.gitignore.j2', details, '.gitignore')
    
    # Render frontend templates
    if details['frontend'] != 'None':
        render_frontend_templates(env, details)

    # Render backend templates
    if details['backend'] != 'None':
        render_backend_templates(env, details)
    
    # Render database templates
    if details['database'] != 'None':
        render_database_templates(env, details)

    logging.info("Template rendering completed successfully.")

def render_template(env: Environment, template_name: str, context: dict, output_path: str):
    """Renders a single template file with the given context."""
    try:
        template = env.get_template(template_name)
        rendered_content = template.render(context)
        
        # Ensure the output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # Write the rendered content to the output file
        with open(output_path, 'w') as f:
            f.write(rendered_content)
        logging.info(f"Rendered template '{template_name}' to '{output_path}'")
    except Exception as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise

def render_frontend_templates(env: Environment, details: dict):
    """Renders frontend-specific templates."""
    frontend = details['frontend'].lower()
    
    if frontend == 'react':
        render_template(env, 'frontend/react/config.js.j2', details, 'frontend/config.js')
        render_template(env, 'frontend/react/index.html.j2', details, 'frontend/index.html')
    elif frontend == 'angular':
        render_template(env, 'frontend/angular/angular.json.j2', details, 'frontend/angular.json')
        render_template(env, 'frontend/angular/main.ts.j2', details, 'frontend/src/main.ts')
        render_template(env, 'frontend/angular/index.html.j2', details, 'frontend/src/index.html')
        render_template(env, 'frontend/angular/styles.css.j2', details, 'frontend/src/styles.css')
    elif frontend == 'vue':
        render_template(env, 'frontend/vue/vue.config.js.j2', details, 'frontend/vue.config.js')
        render_template(env, 'frontend/vue/main.js.j2', details, 'frontend/src/main.js')
        render_template(env, 'frontend/vue/App.vue.j2', details, 'frontend/src/App.vue')
        render_template(env, 'frontend/vue/index.html.j2', details, 'frontend/public/index.html')
    else:
        logging.warning(f"Unknown frontend: {details['frontend']}")

def render_backend_templates(env: Environment, details: dict):
    """Renders backend-specific templates."""
    backend = details['backend'].lower()
    
    if backend == 'django':
        render_template(env, 'backend/django/settings.py.j2', details, 'backend/settings.py')
        render_template(env, 'backend/django/urls.py.j2', details, 'backend/urls.py')
    elif backend == 'flask':
        render_template(env, 'backend/flask/app.py.j2', details, 'backend/app.py')
        render_template(env, 'backend/flask/config.py.j2', details, 'backend/config.py')
        render_template(env, 'backend/flask/requirements.txt.j2', details, 'backend/requirements.txt')
        render_template(env, 'backend/flask/run.py.j2', details, 'backend/run.py')
    elif backend == 'express':
        render_template(env, 'backend/express/app.js.j2', details, 'backend/app.js')
        render_template(env, 'backend/express/config.js.j2', details, 'backend/config.js')
        render_template(env, 'backend/express/routes.js.j2', details, 'backend/routes.js')
        render_template(env, 'backend/express/package.json.j2', details, 'backend/package.json')
    else:
        logging.warning(f"Unknown backend: {details['backend']}")

def render_database_templates(env: Environment, details: dict):
    """Renders database-specific templates."""
    database = details['database'].lower()
    
    if database == 'postgresql':
        render_template(env, 'database/postgresql/config.py.j2', details, 'backend/database_config.py')
    elif database == 'mysql':
        render_template(env, 'database/mysql/config.py.j2', details, 'backend/database_config.py')
    elif database == 'sqlite':
        render_template(env, 'database/sqlite/config.py.j2', details, 'backend/database_config.py')
    elif database == 'mongodb':
        render_template(env, 'database/mongodb/config.py.j2', details, 'backend/database_config.py')
        render_template(env, 'database/mongodb/connection.js.j2', details, 'backend/connection.js')
    else:
        logging.warning(f"Unknown database: {details['database']}")

if __name__ == "__main__":
    # Example usage
    details = {
        'project_name': 'MyProject',
        'project_description': 'A sample project',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'secret_key': 'supersecretkey',
        'debug': True,
        'allowed_hosts': ['localhost', '127.0.0.1'],
        'database_engine': 'postgresql',
        'database_name': 'mydatabase',
        'database_user': 'user',
        'database_password': 'password',
        'database_host': 'localhost',
        'database_port': '5432',
        'api_url': 'http://localhost:8000',
        'repository_url': 'https://github.com/myusername/myproject',
        'license': 'MIT',
        'author': 'Your Name'
    }
    render_project_templates(details)


project_generator.py

import logging
from src.utils.environment_setup import setup_environment
from src.utils.template_renderer import render_project_templates
from src.utils.file_ops import create_project_structure, link_frontend_backend

# Setup logging configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def generate_project(details: dict):
    """
    Orchestrates the entire project generation process.
    
    Args:
        details (dict): Project details containing frontend, backend, and database choices.
    """
    try:
        logging.info("Starting project generation process...")
        create_project_structure(details)
        setup_environment(details)
        render_project_templates(details)
        link_frontend_backend(details['frontend'], details['backend'])
        logging.info("Project generation completed successfully.")
    except Exception as e:
        logging.error(f"Failed to generate project: {str(e)}")
        raise

if __name__ == "__main__":
    # Example usage
    details = {
        'project_name': 'MyPlatformIndependentProject',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'environment': 'production'
    }
    generate_project(details)


core/tech_stack/backend 
    django.py

import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a Django project."""
    try:
        if not is_tool_installed('python'):
            raise EnvironmentError("Python is not installed. Please install it to proceed.")
        
        subprocess.run(['pip', 'install', 'django'], check=True)
        logging.info("Django installed successfully.")

        subprocess.run(['django-admin', 'startproject', 'mydjangoapp'], check=True)
        logging.info("Django project 'mydjangoapp' created successfully.")

        os.chdir('mydjangoapp')
        subprocess.run(['python', 'manage.py', 'migrate'], check=True)
        logging.info("Initial migrations applied successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Django: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a Django project."""
    return """
# Install dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy project files
COPY . /app/

# Set work directory
WORKDIR /app

# Run migrations and start the server
CMD ["python", "manage.py", "migrate"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
"""

def create_requirements_file():
    """Creates a requirements.txt file for the Django project."""
    requirements = [
        "Django>=4.2",
        "gunicorn",
    ]
    with open('requirements.txt', 'w') as file:
        file.write('\n'.join(requirements))
    logging.info("requirements.txt created successfully.")

        
        express.py

import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up an Express.js project."""
    try:
        if not is_tool_installed('npm'):
            raise EnvironmentError("Node.js and npm are not installed. Please install them to proceed.")
        
        os.makedirs('myexpressapp', exist_ok=True)
        os.chdir('myexpressapp')
        subprocess.run(['npm', 'init', '-y'], check=True)
        subprocess.run(['npm', 'install', 'express'], check=True)
        logging.info("Express.js installed successfully.")

        with open('index.js', 'w') as f:
            f.write("""
const express = require('express');
const app = express();

app.get('/', (req, res) => {
  res.send('Hello, World!');
});

app.listen(3000, () => {
  console.log('Server is running on http://localhost:3000');
});
""")
        logging.info("Express project 'myexpressapp' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Express.js: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for an Express.js project."""
    return """
# Install Node.js
RUN apt-get update && apt-get install -y nodejs npm

# Install dependencies
COPY package.json /app/
RUN npm install

# Copy project files
COPY . /app/

# Set work directory
WORKDIR /app

# Start the Express server
CMD ["node", "index.js"]
"""

    flask.py

import subprocess
import os
import logging

def setup():
    """Sets up a Flask project."""
    try:
        subprocess.run(['pip', 'install', 'flask'], check=True)
        logging.info("Flask installed successfully.")

        os.makedirs('myflaskapp', exist_ok=True)
        with open('myflaskapp/app.py', 'w') as f:
            f.write("""
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello_world():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
""")
        logging.info("Flask project 'myflaskapp' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Flask: {str(e)}")
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a Flask project."""
    return """
# Install dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy project files
COPY . /app/

# Set work directory
WORKDIR /app

# Start the Flask app
CMD ["python", "app.py"]
"""

def create_requirements_file():
    """Creates a requirements.txt file for the Flask project."""
    requirements = [
        "Flask>=2.0",
        "gunicorn",
    ]
    with open('requirements.txt', 'w') as file:
        file.write('\n'.join(requirements))
    logging.info("requirements.txt created successfully.")

        php.py

import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a PHP project with Composer."""
    try:
        if not is_tool_installed('composer'):
            raise EnvironmentError("Composer is not installed. Please install it to proceed.")

        os.makedirs('myphpapp', exist_ok=True)
        os.chdir('myphpapp')
        with open('index.php', 'w') as f:
            f.write("""
<?php
echo 'Hello, World!';
?>
""")
        logging.info("PHP project 'myphpapp' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up PHP: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a PHP project."""
    return """
# Use the official PHP image
FROM php:8.1-apache
COPY . /var/www/html/
EXPOSE 80
"""

        spring.py

import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a Spring Boot project."""
    try:
        if not is_tool_installed('curl'):
            raise EnvironmentError("cURL is not installed. Please install it to proceed.")
        
        subprocess.run(['curl', '-G', 'https://start.spring.io/starter.zip', '-d', 'type=maven-project', '-d', 'language=java', '-d', 'bootVersion=3.0.0', '-d', 'baseDir=my-spring-app', '-d', 'dependencies=web', '-o', 'my-spring-app.zip'], check=True)
        subprocess.run(['unzip', 'my-spring-app.zip'], check=True)
        os.chdir('my-spring-app')
        logging.info("Spring Boot project 'my-spring-app' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Spring Boot: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a Spring Boot project."""
    return """
# Use the official maven/Java image to build the app
FROM maven:3.8.5-openjdk-17 AS build
COPY src /home/app/src
COPY pom.xml /home/app
RUN mvn -f /home/app/pom.xml clean package

# Use a smaller base image for running the app
FROM openjdk:17-jdk-slim
COPY --from=build /home/app/target/my-spring-app.jar /usr/local/lib/my-spring-app.jar
EXPOSE 8080
ENTRYPOINT ["java","-jar","/usr/local/lib/my-spring-app.jar"]
"""


core/tech_stack/frontend

        angular.py

import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up an Angular project."""
    try:
        if not is_tool_installed('npm'):
            raise EnvironmentError("Node.js and npm are not installed. Please install them to proceed.")
        
        subprocess.run(['npx', '@angular/cli', 'new', 'myangularapp'], check=True)
        logging.info("Angular project 'myangularapp' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Angular: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for an Angular project."""
    return """
# Install Node.js
RUN apt-get update && apt-get install -y nodejs npm

# Install Angular CLI
RUN npm install -g @angular/cli

# Install dependencies
COPY package.json /app/
RUN npm install

# Copy project files
COPY . /app/

# Build the project
RUN ng build --prod

# Serve the app
CMD ["ng", "serve", "--host", "0.0.0.0"]
"""

        base.py

import os
import logging

def setup():
    """Sets up a basic web project with HTML, CSS, and JavaScript."""
    try:
        os.makedirs('mywebapp', exist_ok=True)
        os.makedirs('mywebapp/css', exist_ok=True)
        os.makedirs('mywebapp/js', exist_ok=True)

        with open('mywebapp/index.html', 'w') as f:
            f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Web App</title>
    <link rel="stylesheet" href="css/styles.css">
</head>
<body>
    <h1>Hello, World!</h1>
    <script src="js/scripts.js"></script>
</body>
</html>
""")
        with open('mywebapp/css/styles.css', 'w') as f:
            f.write("""
body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    background-color: #f4f4f4;
}
h1 {
    color: #333;
}
""")
        with open('mywebapp/js/scripts.js', 'w') as f:
            f.write("""
document.addEventListener('DOMContentLoaded', function() {
    console.log('Hello, World!');
});
""")

        logging.info("Basic web project 'mywebapp' created successfully.")
    except Exception as e:
        logging.error(f"Failed to set up basic web project: {str(e)}")
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a basic web project."""
    return """
# Use the official Nginx image for static web serving
FROM nginx:alpine
COPY ./mywebapp /usr/share/nginx/html
EXPOSE 80
"""

        react.py

import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a React project."""
    try:
        if not is_tool_installed('npm'):
            raise EnvironmentError("Node.js and npm are not installed. Please install them to proceed.")
        
        subprocess.run(['npx', 'create-react-app', 'myreactapp'], check=True)
        logging.info("React project 'myreactapp' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up React: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a React project."""
    return """
# Install Node.js
RUN apt-get update && apt-get install -y nodejs npm

# Install dependencies
COPY package.json /app/
RUN npm install

# Copy project files
COPY . /app/

# Build the project
RUN npm run build

# Serve the app
CMD ["npm", "start"]
"""

        vue.py
import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a Vue.js project."""
    try:
        if not is_tool_installed('npm'):
            raise EnvironmentError("Node.js and npm are not installed. Please install them to proceed.")
        
        subprocess.run(['npx', '@vue/cli', 'create', 'myvueapp'], check=True)
        logging.info("Vue project 'myvueapp' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Vue: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a Vue.js project."""
    return """
# Install Node.js
RUN apt-get update && apt-get install -y nodejs npm

# Install Vue CLI
RUN npm install -g @vue/cli

# Install dependencies
COPY package.json /app/
RUN npm install

# Copy project files
COPY . /app/

# Build the project
RUN npm run build

# Serve the app
CMD ["npm", "run", "serve"]
"""


core/tech_stack/database

        mongodb.py

import subprocess
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a MongoDB database."""
    try:
        if not is_tool_installed('mongod'):
            raise EnvironmentError("MongoDB is not installed. Please install it to proceed.")
        
        logging.info("MongoDB is already installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up MongoDB: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for MongoDB."""
    return """
# Install MongoDB
RUN apt-get update && apt-get install -y mongodb

# Set environment variables (if needed)
# ENV MONGO_INITDB_ROOT_USERNAME=myuser
# ENV MONGO_INITDB_ROOT_PASSWORD=mypassword

# Expose MongoDB port
EXPOSE 27017

# Run MongoDB
CMD ["mongod"]
"""

        mysql.py
import subprocess
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a MySQL database."""
    try:
        if not is_tool_installed('mysql'):
            raise EnvironmentError("MySQL is not installed. Please install it to proceed.")
        
        logging.info("MySQL is already installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up MySQL: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for MySQL."""
    return """
# Install MySQL
RUN apt-get update && apt-get install -y mysql-server

# Set environment variables
ENV MYSQL_DATABASE=mydatabase
ENV MYSQL_USER=myuser
ENV MYSQL_PASSWORD=mypassword
ENV MYSQL_ROOT_PASSWORD=rootpassword

# Expose MySQL port
EXPOSE 3306

# Run MySQL
CMD ["mysqld"]
"""

        postgresql.py


import subprocess
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a PostgreSQL database."""
    try:
        if not is_tool_installed('psql'):
            raise EnvironmentError("PostgreSQL is not installed. Please install it to proceed.")
        
        logging.info("PostgreSQL is already installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up PostgreSQL: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for PostgreSQL."""
    return """
# Install PostgreSQL
RUN apt-get update && apt-get install -y postgresql postgresql-contrib

# Set environment variables
ENV POSTGRES_DB=mydatabase
ENV POSTGRES_USER=myuser
ENV POSTGRES_PASSWORD=mypassword

# Expose PostgreSQL port
EXPOSE 5432

# Run PostgreSQL
CMD ["postgres"]
"""

        sqlite.py

import logging

def setup():
    """Sets up a SQLite database."""
    try:
        logging.info("SQLite setup is typically not required as it's a file-based database.")
    except Exception as e:
        logging.error(f"Failed to set up SQLite: {str(e)}")
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for SQLite."""
    return """
# Install SQLite (usually already installed)
RUN apt-get update && apt-get install -y sqlite3

# Set environment variables (if needed)
# ENV DATABASE_URL=sqlite:///mydatabase.db

# SQLite typically runs within the application process, so no CMD is necessary
"""
templates/backend/django
settings.py.j2

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECRET_KEY = '{{ secret_key }}'

DEBUG = {{ debug }}

ALLOWED_HOSTS = {{ allowed_hosts }}

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Your apps here
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = '{{ project_name }}.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = '{{ project_name }}.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.{{ database_engine }}',
        'NAME': os.path.join(BASE_DIR, '{{ database_name }}'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_L10N = True

USE_TZ = True

STATIC_URL = '/static/'

        urls.py.j2
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
]


templates/backend/express
        app.js.j2
const express = require('express');
const app = express();

app.get('/', (req, res) => {
    res.send('Hello World!');
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});

        config.js.j2
module.exports = {
    secretKey: '{{ secret_key }}',
    dbUrl: '{{ database_url }}'
};

        package.json.j2
{
  "name": "{{ project_name }}",
  "version": "1.0.0",
  "description": "{{ project_description }}",
  "main": "app.js",
  "scripts": {
    "start": "node app.js"
  },
  "dependencies": {
    "express": "^4.17.1"
  },
  "author": "{{ author }}",
  "license": "MIT"
}

        routes.js.j2
const express = require('express');
const router = express.Router();

router.get('/', (req, res) => {
    res.send('API is working');
});

module.exports = router;

templates/backend/Flask
        app.py.j2
from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return "Hello, World!"

if __name__ == "__main__":
    app.run(debug={{ debug }})

        config.py.j2
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or '{{ secret_key }}'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or '{{ database_url }}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

        requirements.txt.j2
Flask==2.1.0
Flask-SQLAlchemy==2.5.1
python-dotenv==0.19.0

        run.py.j2
from app import app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

templates/backend/php

        app.py.j2
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello_world():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run(debug=True)

        config.py.j2
# Configuration for {{ backend }} backend

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.{{ database.lower() }}',
        'NAME': 'mydatabase',
        'USER': 'user',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

{% if backend == 'Django' %}
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Add your app here
]
{% elif backend == 'Flask' %}
# Flask-specific settings
DEBUG = True
{% endif %}

templates/common
        .gitignore.j2
# General
*.log
*.tmp
*.cache
*.bak
*.swp
.DS_Store
*.env
*.key
*.pem
*.crt
logs/
*.log

# Python
__pycache__/
*.py[cod]
*.pyo
*.pyd
.Python
{% if backend == "Django" or backend == "Flask" %}
venv/
env/
{% endif %}

{% if backend == "Django" %}
# Django
*.sqlite3
*.pyc
db.sqlite3
/media/
{% endif %}

{% if backend == "Flask" %}
# Flask
instance/
.webassets-cache
*.pyc
*.pyo
*.pyd
{% endif %}

{% if frontend == "React" or frontend == "Angular" or frontend == "Vue" %}
# Node.js
node_modules/
npm-debug.log
yarn-error.log
{% endif %}

{% if frontend == "React" %}
# React
build/
dist/
{% endif %}

{% if frontend == "Angular" %}
# Angular
dist/
.idea/
.vscode/
*.sublime-project
*.sublime-workspace
{% endif %}

{% if frontend == "Vue" %}
# Vue
dist/
*.env.local
*.env.*.local
{% endif %}

# IDEs and Editors
.idea/
.vscode/
*.sublime-project
*.sublime-workspace

# OS-specific
# MacOS
.DS_Store
.AppleDouble
.LSOverride

# Windows
Thumbs.db
ehthumbs.db
Desktop.ini
$RECYCLE.BIN/

# Linux
*~

# Docker
docker-compose.override.yml
.env

# Secrets
*.env
*.key
*.pem
*.crt

# Logs
logs/
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

        README.md.j2
# {{ project_name }}

{{ project_description }}

## Table of Contents

- [Project Overview](#project-overview)
- [Tech Stack](#tech-stack)
- [Setup Instructions](#setup-instructions)
- [Usage](#usage)
- [Contributing](#contributing)
- [License](#license)

## Project Overview

{{ project_name }} is a {{ project_type }} application built using the following technologies:

- **Frontend**: {{ frontend }}
- **Backend**: {{ backend }}
- **Database**: {{ database }}

## Tech Stack

- **Frontend**: {{ frontend }}
  - Description: {{ frontend_description }}
- **Backend**: {{ backend }}
  - Description: {{ backend_description }}
- **Database**: {{ database }}
  - Description: {{ database_description }}

## Setup Instructions

### Prerequisites

Make sure you have the following installed:

- {{ prerequisites }}

### Installation

1. Clone the repository:
    ```bash
    git clone {{ repository_url }}
    ```
2. Navigate to the project directory:
    ```bash
    cd {{ project_name }}
    ```
3. Follow the specific setup instructions based on your selected stack:

    {% if frontend != 'None' %}
    ### Frontend Setup ({{ frontend }})

    ```bash
    cd frontend
    {{ frontend_setup_command }}
    ```

    {% endif %}

    ### Backend Setup ({{ backend }})

    ```bash
    cd backend
    {{ backend_setup_command }}
    ```

    {% if database != 'None' %}
    ### Database Setup ({{ database }})

    ```bash
    {{ database_setup_command }}
    ```

    {% endif %}

### Usage

To start the application, use the following commands:

{% if frontend != 'None' %}
- **Frontend**:
    ```bash
    cd frontend
    {{ frontend_run_command }}
    ```

{% endif %}

- **Backend**:
    ```bash
    cd backend
    {{ backend_run_command }}
    ```

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a new branch (`git checkout -b feature-branch`).
3. Make your changes and commit them (`git commit -m 'Add some feature'`).
4. Push to the branch (`git push origin feature-branch`).
5. Create a new Pull Request.

## License

This project is licensed under the {{ license }} License - see the [LICENSE](LICENSE) file for details.

templates/database/mongodb
        config.py.j2
        MONGO_URI = "mongodb://{{ database_user }}:{{ database_password }}@{{ database_host }}:{{ database_port }}/{{ database_name }}"

        connection.js.j2
        const mongoose = require('mongoose');

mongoose.connect('{{ MONGO_URI }}', {});

const db = mongoose.connection;

db.on('error', console.error.bind(console, 'connection error:'));
db.once('open', () => {
  console.log('Connected to MongoDB');
});

module.exports = db;


templates/database/postgresql
        config.py.j2
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': '{{ database_name }}',
        'USER': '{{ database_user }}',
        'PASSWORD': '{{ database_password }}',
        'HOST': '{{ database_host }}',
        'PORT': '{{ database_port }}',
    }
}

templates/database/mysql
        config.py.j2
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': '{{ database_name }}',
        'USER': '{{ database_user }}',
        'PASSWORD': '{{ database_password }}',
        'HOST': '{{ database_host }}',
        'PORT': '{{ database_port }}',
    }
}


templates/database/sqlite
        config.py.j2
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, '{{ database_name }}.sqlite3'),
    }
}

templates/frontend/angular
        index.html.j2
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{{ project_name }}</title>
  <base href="/">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/x-icon" href="favicon.ico">
</head>
<body>
  <app-root></app-root>
</body>
</html>

        angular.json.j2
 {
  "$schema": "./node_modules/@angular/cli/lib/config/schema.json",
  "version": 1,
  "newProjectRoot": "projects",
  "projects": {
    "{{ project_name }}": {
      "projectType": "application",
      "schematics": {},
      "root": "",
      "sourceRoot": "src",
      "prefix": "app",
      "architect": {
        "build": {
          "builder": "@angular-devkit/build-angular:browser",
          "options": {
            "outputPath": "dist/{{ project_name }}",
            "index": "src/index.html",
            "main": "src/main.ts",
            "polyfills": "src/polyfills.ts",
            "tsConfig": "tsconfig.app.json"
          }
        }
      }
    }
  },
  "defaultProject": "{{ project_name }}"
}

        main.ts.j2
import { platformBrowserDynamic } from '@angular/platform-browser-dynamic';
import { AppModule } from './app/app.module';

platformBrowserDynamic().bootstrapModule(AppModule)
  .catch(err => console.error(err));
 
        styles.css.j2
/* You can add global styles to this file, and also import other style files */
body {
    font-family: Arial, sans-serif;
}

templates/frontend/react
        config.js.j2
export const config = {
    API_URL: "{{ api_url }}",
    ENVIRONMENT: "{{ environment }}"
};

        index.html.j2
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ project_name }}</title>
</head>
<body>
    <div id="root"></div>
    <script src="index.js"></script>
</body>
</html>

templates/frontend/vue
        config.js.j2
// Configuration for {{ frontend }} frontend

export const config = {
  apiBaseUrl: 'http://localhost:8000/api',
  {% if frontend == 'React' %}
  reactStrictMode: true,
  {% elif frontend == 'Angular' %}
  enableProdMode: false,
  {% elif frontend == 'Vue' %}
  devtools: true,
  {% endif %}
};

        index.html.j2
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ project_type }} - {{ frontend }} Application</title>
</head>
<body>
  <div id="app"></div>
  {% if frontend == 'React' %}
  <script src="bundle.js"></script>
  {% elif frontend == 'Angular' %}
  <script src="main.js"></script>
  {% elif frontend == 'Vue' %}
  <script src="app.js"></script>
  {% endif %}
</body>
</html>

templates/config.js.j2

// Configuration for {{ frontend }} frontend

export const config = {
  apiBaseUrl: 'http://localhost:8000/api',
  {% if frontend == 'React' %}
  reactStrictMode: true,
  {% elif frontend == 'Angular' %}
  enableProdMode: false,
  {% elif frontend == 'Vue' %}
  devtools: true,
  {% endif %}
};

templates/index.html.j2
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ project_type }} - {{ frontend }} Application</title>
</head>
<body>
  <div id="app"></div>
  {% if frontend == 'React' %}
  <script src="bundle.js"></script>
  {% elif frontend == 'Angular' %}
  <script src="main.js"></script>
  {% elif frontend == 'Vue' %}
  <script src="app.js"></script>
  {% endif %}
</body>
</html>

