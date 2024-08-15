|____.travis.yml
|____HISTORY.rst
|____requirements_dev.txt
|____tox.ini
|____README.rst
|____.github
| |____ISSUE_TEMPLATE.md
|____docs
| |____installation.rst
| |____make.bat
| |____Makefile
| |____authors.rst
| |____conf.py
| |____usage.rst
| |____history.rst
| |____index.rst
| |____readme.rst
| |____contributing.rst
|____AUTHORS.rst
|____.gitignore
|____.editorconfig
|____pyproject.toml
|____Makefile
|____.pytest_cache
| |____.gitignore
| |____v
| | |____cache
| | | |____stepwise
| | | |____lastfailed
| | | |____nodeids
| |____CACHEDIR.TAG
| |____README.md
|____MANIFEST.in
|____ruff.toml
|____show_tree.sh
|____src
| |____root_bricks
| | |____utils
| | | |____logger.py
| | | |____template_renderer.py
| | | |____file_ops.py
| | | |____env_setup.py
| | | |______init__.py
| | | |____error_handler.py
| | |____cli
| | | |____interactive.py
| | | |____commands.py
| | | |______init__.py
| | |____cli.py
| | |____templates
| | | |____database
| | | | |____sqlite
| | | | | |____config.py.j2
| | | | |____postgresql
| | | | | |____config.py.j2
| | | | |____mysql
| | | | | |____config.py.j2
| | | | |____mongodb
| | | | | |____connection.js.j2
| | | | | |____config.py.j2
| | | |____frontend
| | | | |____vue
| | | | | |____vue.config.js.j2
| | | | | |____index.html.j2
| | | | | |____main.js.j2
| | | | | |____App.vue.j2
| | | | |____angular
| | | | | |____angular.json.j2
| | | | | |____styles.css.j2
| | | | | |____main.ts.j2
| | | | | |____ index.html.j2
| | | | |____react
| | | | | |____config.js.j2
| | | | | |____index.html.j2
| | | | |____config.js.j2
| | | | |____index.html.j2
| | | |____backend
| | | | |____express
| | | | | |____package.json.j2
| | | | | |____config.js.j2
| | | | | |____routes.js.j2
| | | | | |____app.js.j2
| | | | |____php
| | | | |____config.py.j2
| | | | |____app.py.j2
| | | | |____django
| | | | | |____settings.py.j2
| | | | | |____urls.py.j2
| | | | |____flask
| | | | | |____requirements.txt.j2
| | | | | |____run.py.j2
| | | | | |____config.py.j2
| | | | | |____app.py.j2
| | | |____common
| | | | |____README.md.j2
| | | | |____.gitignore.j2
| | |____core
| | | |____tech_stack
| | | | |____database
| | | | | |____postgresql.py
| | | | | |____mysql.py
| | | | | |____sqlite.py
| | | | | |____mongodb.py
| | | | |____frontend
| | | | | |____vue.py
| | | | | |____angular.py
| | | | | |____base.py
| | | | | |____react.py
| | | | |____backend
| | | | | |____express.py
| | | | | |____flask.py
| | | | | |____django.py
| | | | | |____php.py
| | | | | |____spring(java).py
| | | |____stack_selection.py
| | | |______init__.py
| | | |____project_generator.py
| | |______init__.py
| | |____config
| | | |____global_config.py
| | | |____Flask.md
| | | |____django.md
| | | |____Creative file
| | | | |____ProjectWorking.md
| | | |____datascience.md
| | | |______init__.py
| | | |____user_config.py
| | | |____spring.md
| | | |____mern.md
| | | |____dbconfig.md
| | | |____php.md
| | | |____db_config.py
| | |____root_bricks.py
|____LICENSE
|____CODE_OF_CONDUCT.rst
|____CONTRIBUTING.rst
|____tests
| |____test_interactive.py
| |____conftest.py
| |____test_root_bricks.py
| |____test_commands.py
| |____test_integration.py
| |____test_project_generator.py
| |______init__.py
| |____test_env_setup.py
|____README.md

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


tech_stack/backend 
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


tech_stack/frontend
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


tech_stack/database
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

