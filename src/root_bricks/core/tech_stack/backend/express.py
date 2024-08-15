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
