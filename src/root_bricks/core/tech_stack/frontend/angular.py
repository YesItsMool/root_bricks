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
