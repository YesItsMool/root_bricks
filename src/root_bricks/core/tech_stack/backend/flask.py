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
