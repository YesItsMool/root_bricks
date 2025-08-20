# src/root_bricks/core/tech_stack/database/mongodb.py

import subprocess
import logging
import os
import sys

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("mongodb_setup.log"),
        logging.StreamHandler()
    ]
)

class MongoDBSetupError(Exception):
    """Custom exception for errors during MongoDB setup."""
    pass

def setup(details: dict):
    """
    Sets up a MongoDB instance by ensuring MongoDB is installed and
    creates a basic MongoDB configuration file.
    
    Raises:
        MongoDBSetupError: If MongoDB setup fails.
    """
    try:
        logging.info("Starting MongoDB setup...")

        # Step 1: Check if MongoDB is installed
        _check_mongodb_installed()

        # Step 2: Create a basic MongoDB configuration file
        _create_mongodb_configuration(details)

        logging.info("MongoDB setup completed successfully.")
    except Exception as e:
        logging.error(f"Failed to set up MongoDB: {str(e)}")
        raise MongoDBSetupError(f"Failed to set up MongoDB: {str(e)}") from e

def _check_mongodb_installed():
    """Checks if MongoDB is installed."""
    try:
        logging.info("Checking if MongoDB is installed...")
        subprocess.run(['mongod', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        logging.info("MongoDB is installed.")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        logging.error("MongoDB is not installed or not found in PATH.")
        raise MongoDBSetupError(
            "MongoDB is not installed or not found in PATH. "
            "See https://www.mongodb.com/docs/manual/installation/ for installation instructions."
        ) from e

def _create_mongodb_configuration(details: dict):
    """Creates a basic MongoDB configuration file."""
    try:
        logging.info("Creating MongoDB configuration file...")

        config_content = """
# MongoDB Configuration
net:
  port: 27017
  bindIp: 127.0.0.1

storage:
  dbPath: /data/db
  journal:
    enabled: true

systemLog:
  destination: file
  path: /var/log/mongodb/mongod.log
  logAppend: true
"""

        # Check if the script is run as root
        if os.geteuid() == 0:
            config_dir = '/etc/mongod'
            config_path = '/etc/mongod/mongod.conf'
        else:
            logging.warning("No root privileges. Using user directory for MongoDB configuration.")
            config_dir = os.path.expanduser('~/mongodb')
            config_path = os.path.join(config_dir, 'mongod.conf')

        os.makedirs(config_dir, exist_ok=True)
        with open(config_path, 'w') as config_file:
            config_file.write(config_content)
        logging.info(f"MongoDB configuration file created successfully at {config_path}.")

    except PermissionError as e:
        logging.error(f"Permission denied: {str(e)}. Please run the script with elevated privileges (e.g., sudo).")
        raise MongoDBSetupError("Failed to create MongoDB configuration file due to permission error.") from e
    except Exception as e:
        logging.error(f"Failed to create MongoDB configuration file: {str(e)}")
        raise MongoDBSetupError("Failed to create MongoDB configuration file.") from e

def docker_configuration():
    """
    Returns Dockerfile configuration for MongoDB.

    Returns:
        str: Dockerfile content for MongoDB.
    """
    logging.info("Creating Dockerfile content for MongoDB...")
    return """
# Use the official MongoDB image
FROM mongo:latest

# Set environment variables
ENV MONGO_INITDB_ROOT_USERNAME=admin
ENV MONGO_INITDB_ROOT_PASSWORD=password

# Expose MongoDB port
EXPOSE 27017

# Command to run MongoDB
CMD ["mongod"]
"""

if __name__ == "__main__":
    details = {
        'project_name': 'myproject',
        'database_name': 'default_db',
        'database_host': 'localhost',
        'database_port': '27017'
    }
    setup(details)
