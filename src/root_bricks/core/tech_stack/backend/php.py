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
