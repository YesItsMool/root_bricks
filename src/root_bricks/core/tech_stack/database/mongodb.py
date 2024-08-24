# src/root_bricks/core/tech_stack/database/mongodb.py

import subprocess
import logging
import os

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

def setup():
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
        _create_mongodb_configuration()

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
    except subprocess.CalledProcessError as e:
        logging.error("MongoDB is not installed.")
        raise MongoDBSetupError("MongoDB is not installed. Please install MongoDB.") from e

def _create_mongodb_configuration():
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

        os.makedirs('/etc/mongod', exist_ok=True)
        with open('/etc/mongod/mongod.conf', 'w') as config_file:
            config_file.write(config_content)
        logging.info("MongoDB configuration file created successfully.")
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
    setup()
