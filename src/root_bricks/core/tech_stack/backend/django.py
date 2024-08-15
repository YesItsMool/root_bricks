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
    project_name = 'mydjangoapp'
    try:
        # Ensure python and django-admin are installed
        if not is_tool_installed('python'):
            raise EnvironmentError("Python is not installed. Please install it to proceed.")
        if not is_tool_installed('django-admin'):
            raise EnvironmentError("django-admin is not installed. Please install Django to proceed.")
        
        # Mocked subprocess.run during tests should simulate a successful project creation
        subprocess.run(['pip', 'install', 'django'], check=True)
        logging.info("Django installed successfully.")

        # Use the temporary directory or actual path for creating the project
        project_path = os.path.join(os.getcwd(), project_name)
        subprocess.run(['django-admin', 'startproject', project_name], check=True)
        logging.info(f"Django project '{project_name}' created successfully at '{project_path}'.")

        # Check if the project directory exists before changing to it
        if os.path.isdir(project_path):
            os.chdir(project_path)
            logging.info(f"Changed working directory to '{project_path}'.")
        else:
            raise FileNotFoundError(f"Directory '{project_path}' was not found after attempting to create it.")

        # Apply initial migrations
        subprocess.run(['python', 'manage.py', 'migrate'], check=True)
        logging.info("Initial migrations applied successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Django: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise
    except FileNotFoundError as e:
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
