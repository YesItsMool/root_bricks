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
