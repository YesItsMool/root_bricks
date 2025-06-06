Commands.py
import typer
import logging
from src.root_bricks.cli.interactive import gather_project_details
from src.root_bricks.core.project_generator import generate_project
from src.root_bricks.utils.env_setup import setup_environment
from src.root_bricks.utils.template_renderer import render_project_templates
from src.root_bricks.utils.error_handler import handle_error

# Initialize the Typer app
app = typer.Typer()

@app.command(name="create-project")  # Explicitly name the command
def create_project():
    """Create a new project with an interactive setup."""
    logging.info("Starting interactive project setup")
    try:
        # Gather project details through interactive prompts
        project_details = gather_project_details()
        logging.info(f"Project details gathered: {project_details}")
        
        # Set up the environment (e.g., virtual environment, Dockerfile, etc.)
        setup_environment(project_details)
        logging.info("Environment setup completed")

        # Render project templates based on selected technologies
        render_project_templates(project_details)
        logging.info("Project templates rendered successfully")

        # Generate the project (create directories, files, etc.)
        generate_project(project_details)
        logging.info("Project generation completed successfully")

    except Exception as e:
        handle_error(e)  # Use the custom error handling function
        typer.echo("An error occurred during project creation.")
    else:
        typer.echo("Project created successfully.")
    finally:
        logging.info("Project creation process finished")

if __name__ == "__main__":
    app()


interactive.py

import typer
import logging
from src.root_bricks.cli.interactive import gather_project_details
from src.root_bricks.core.project_generator import generate_project
from src.root_bricks.utils.env_setup import setup_environment
from src.root_bricks.utils.template_renderer import render_project_templates
from src.root_bricks.utils.error_handler import handle_error

# Initialize the Typer app
app = typer.Typer()

@app.command(name="create-project")  # Explicitly name the command
def create_project():
    """Create a new project with an interactive setup."""
    logging.info("Starting interactive project setup")
    try:
        # Gather project details through interactive prompts
        project_details = gather_project_details()
        logging.info(f"Project details gathered: {project_details}")
        
        # Set up the environment (e.g., virtual environment, Dockerfile, etc.)
        setup_environment(project_details)
        logging.info("Environment setup completed")

        # Render project templates based on selected technologies
        render_project_templates(project_details)
        logging.info("Project templates rendered successfully")

        # Generate the project (create directories, files, etc.)
        generate_project(project_details)
        logging.info("Project generation completed successfully")

    except Exception as e:
        handle_error(e)  # Use the custom error handling function
        typer.echo("An error occurred during project creation.")
    else:
        typer.echo("Project created successfully.")
    finally:
        logging.info("Project creation process finished")

if __name__ == "__main__":
    app()


Core/
project_generator.py

import os
import logging
from src.root_bricks.utils.file_ops import create_project_structure, link_frontend_backend
from src.root_bricks.utils.template_renderer import render_project_templates  # Assuming you have this function

def generate_project(details: dict):
    """
    Generates the project structure and links frontend and backend if applicable.

    Args:
        details (dict): A dictionary containing project details such as type, frontend, backend, and database.

    Raises:
        RuntimeError: If project generation fails at any step.
    """
    try:
        logging.info("Starting project structure creation.")
        create_project_structure(details['type'])
        logging.info(f"Project structure created for {details['type']}.")

        # Render the project templates
        logging.info("Starting template rendering.")
        render_project_templates(details)
        logging.info("Template rendering completed successfully.")

        if details.get('frontend') != 'None' and details.get('backend') != 'None':
            logging.info(f"Linking frontend ({details['frontend']}) with backend ({details['backend']}).")
            link_frontend_backend(details['frontend'], details['backend'])
            logging.info("Frontend and backend linked successfully.")

        logging.info("Project generation completed successfully.")
    except Exception as e:
        logging.error(f"Error during project generation: {str(e)}")
        raise RuntimeError(f"Failed to generate project: {str(e)}")

env_setup.py
import os
import subprocess
import logging
import platform

def setup_environment(details: dict) -> None:
    """
    Sets up the environment for the project, including creating a virtual environment,
    setting up the database, and generating a Dockerfile if needed.
    """
    try:
        create_virtual_env('.venv')
        
        if details['database'] != 'None':
            setup_database(details['database'])
        
        if details['frontend'] != 'None' or details['backend'] != 'None':
            create_dockerfile(details)

        logging.info("Environment setup completed successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Subprocess error during environment setup: {e.stderr}")
        raise RuntimeError(f"Environment setup failed: {str(e)}")
    except Exception as e:
        logging.error(f"Unexpected error during environment setup: {str(e)}")
        raise

def create_virtual_env(env_name='venv'):
    """
    Creates a virtual environment for the project.
    """
    command = ['python', '-m', 'venv', env_name] if platform.system() == 'Windows' else ['python3', '-m', 'venv', env_name]
    
    try:
        subprocess.run(command, check=True)
        logging.info(f"Virtual environment '{env_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create virtual environment: {str(e)}")
        raise

def setup_database(db_type: str):
    """
    Sets up the selected database by installing dependencies and creating configuration files.
    """
    try:
        # Example logic: Install dependencies based on the database type
        if db_type == "PostgreSQL":
            subprocess.run(['pip', 'install', 'psycopg2-binary'], check=True)
        elif db_type == "MySQL":
            subprocess.run(['pip', 'install', 'mysql-connector-python'], check=True)
        # Additional database setup logic as needed
        
        logging.info(f"Database '{db_type}' setup completed successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up database '{db_type}': {str(e)}")
        raise

def create_dockerfile(details: dict):
    """
    Creates a Dockerfile based on the selected frontend and backend technologies.
    """
    try:
        dockerfile_content = "FROM python:3.10-slim\n"
        
        if details['frontend'] != 'None':
            dockerfile_content += "# Frontend setup\n"
            dockerfile_content += "RUN npm install && npm run build\n"
        
        if details['backend'] != 'None':
            dockerfile_content += "# Backend setup\n"
            dockerfile_content += "COPY . /app\n"
            dockerfile_content += "WORKDIR /app\n"
            dockerfile_content += "RUN pip install -r requirements.txt\n"
            dockerfile_content += f"CMD [\"python\", \"-m\", \"{details['backend'].lower()}\"]\n"
        
        with open('Dockerfile', 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        
        logging.info("Dockerfile created successfully.")
    except Exception as e:
        logging.error(f"Failed to create Dockerfile: {str(e)}")
        raise

if __name__ == "__main__":
    # Example usage
    details = {
        'type': 'Web Development',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL'
    }
    setup_environment(details)


file_ops.py
import os
import shutil
import logging

def create_project_structure(project_type: str):
    """
    Creates the base project directory structure based on the project type.
    """
    try:
        if project_type == 'Web Development':
            os.makedirs('frontend', exist_ok=True)
            os.makedirs('backend', exist_ok=True)
        elif project_type == 'App Development':
            os.makedirs('app', exist_ok=True)
        elif project_type == 'Data Science':
            os.makedirs('notebooks', exist_ok=True)
            os.makedirs('data', exist_ok=True)
        logging.info(f"Project structure created for {project_type}")
    except Exception as e:
        logging.error(f"Failed to create project structure: {str(e)}")
        raise

def link_frontend_backend(frontend: str, backend: str):
    """
    Links the frontend and backend directories in some meaningful way.
    """
    try:
        # For simplicity, this function can just log the action.
        # Actual linking logic would depend on the specific requirements.
        logging.info(f"Linked {frontend} frontend with {backend} backend")
    except Exception as e:
        logging.error(f"Failed to link frontend and backend: {str(e)}")
        raise


template_render.py

from jinja2 import Environment, FileSystemLoader
import os
import logging

def render_project_templates(details: dict):
    # Correct the path to the templates directory
    template_dir = os.path.join(os.path.dirname(__file__), '../templates')
    logging.info(f"Using template directory: {template_dir}")

    try:
        # Initialize the Jinja2 environment
        env = Environment(loader=FileSystemLoader(template_dir))
        context = {
            "project_type": details['type'],
            "frontend": details.get('frontend'),
            "backend": details.get('backend'),
            "database": details.get('database'),
        }

        # Render templates based on the provided context
        logging.info(f"Rendering common/README.md.j2 to README.md")
        render_template(env, 'common/README.md.j2', context, 'README.md')

        logging.info(f"Rendering common/.gitignore.j2 to .gitignore")
        render_template(env, 'common/.gitignore.j2', context, '.gitignore')

        if details.get('frontend') != 'None':
            logging.info(f"Rendering frontend templates")
            render_template(env, 'frontend/config.js.j2', context, 'frontend/config.js')
            render_template(env, 'frontend/index.html.j2', context, 'frontend/index.html')

        if details.get('backend') != 'None':
            logging.info(f"Rendering backend templates")
            render_template(env, 'backend/config.py.j2', context, 'backend/config.py')
            render_template(env, 'backend/app.py.j2', context, 'backend/app.py')

        logging.info("Project templates rendered successfully")
    except Exception as e:
        logging.error(f"Error during template rendering: {str(e)}")
        raise

def render_template(env: Environment, template_name: str, context: dict, output_path: str):
    try:
        # Load and render the template
        template = env.get_template(template_name)
        rendered_content = template.render(context)
        
        # Ensure the output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir:  # Only create the directory if the path is non-empty
            os.makedirs(output_dir, exist_ok=True)

        # Write the rendered content to the output file
        with open(output_path, 'w') as f:
            f.write(rendered_content)
        logging.info(f"Rendered template '{template_name}' to '{output_path}'")
    except Exception as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise

Project_generator.py
import os
import logging
from src.root_bricks.utils.file_ops import create_project_structure, link_frontend_backend
from src.root_bricks.utils.template_renderer import render_project_templates  # Assuming you have this function

def generate_project(details: dict):
    """
    Generates the project structure and links frontend and backend if applicable.

    Args:
        details (dict): A dictionary containing project details such as type, frontend, backend, and database.

    Raises:
        RuntimeError: If project generation fails at any step.
    """
    try:
        logging.info("Starting project structure creation.")
        create_project_structure(details['type'])
        logging.info(f"Project structure created for {details['type']}.")

        # Render the project templates
        logging.info("Starting template rendering.")
        render_project_templates(details)
        logging.info("Template rendering completed successfully.")

        if details.get('frontend') != 'None' and details.get('backend') != 'None':
            logging.info(f"Linking frontend ({details['frontend']}) with backend ({details['backend']}).")
            link_frontend_backend(details['frontend'], details['backend'])
            logging.info("Frontend and backend linked successfully.")

        logging.info("Project generation completed successfully.")
    except Exception as e:
        logging.error(f"Error during project generation: {str(e)}")
        raise RuntimeError(f"Failed to generate project: {str(e)}")

