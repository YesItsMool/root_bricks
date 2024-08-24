# src/root_bricks/core/tech_stack/database/postgresql.py

import subprocess
import logging
import os

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("postgresql_setup.log"),
        logging.StreamHandler()
    ]
)

class PostgreSQLSetupError(Exception):
    """Custom exception for errors during PostgreSQL setup."""
    pass

def setup():
    """
    Sets up a PostgreSQL instance by ensuring PostgreSQL is installed and
    creates a basic PostgreSQL configuration file.
    
    Raises:
        PostgreSQLSetupError: If PostgreSQL setup fails.
    """
    try:
        logging.info("Starting PostgreSQL setup...")

        # Step 1: Check if PostgreSQL is installed
        _check_postgresql_installed()

        # Step 2: Create a basic PostgreSQL configuration file
        _create_postgresql_configuration()

        logging.info("PostgreSQL setup completed successfully.")
    except Exception as e:
        logging.error(f"Failed to set up PostgreSQL: {str(e)}")
        raise PostgreSQLSetupError(f"Failed to set up PostgreSQL: {str(e)}") from e

def _check_postgresql_installed():
    """Checks if PostgreSQL is installed."""
    try:
        logging.info("Checking if PostgreSQL is installed...")
        subprocess.run(['psql', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        logging.info("PostgreSQL is installed.")
    except subprocess.CalledProcessError as e:
        logging.error("PostgreSQL is not installed.")
        raise PostgreSQLSetupError("PostgreSQL is not installed. Please install PostgreSQL.") from e

def _create_postgresql_configuration():
    """Creates a basic PostgreSQL configuration file."""
    try:
        logging.info("Creating PostgreSQL configuration file...")

        config_content = """
# PostgreSQL Configuration
listen_addresses = '*'
port = 5432
max_connections = 100
shared_buffers = 128MB
log_destination = 'stderr'
logging_collector = on
log_directory = 'pg_log'
log_filename = 'postgresql-%a.log'
datestyle = 'iso, mdy'
timezone = 'UTC'
"""

        os.makedirs('/etc/postgresql/conf.d', exist_ok=True)
        with open('/etc/postgresql/conf.d/postgresql.conf', 'w') as config_file:
            config_file.write(config_content)
        logging.info("PostgreSQL configuration file created successfully.")
    except Exception as e:
        logging.error(f"Failed to create PostgreSQL configuration file: {str(e)}")
        raise PostgreSQLSetupError("Failed to create PostgreSQL configuration file.") from e

def docker_configuration():
    """
    Returns Dockerfile configuration for PostgreSQL.

    Returns:
        str: Dockerfile content for PostgreSQL.
    """
    logging.info("Creating Dockerfile content for PostgreSQL...")
    return """
# Use the official PostgreSQL image
FROM postgres:latest

# Set environment variables
ENV POSTGRES_DB=mydatabase
ENV POSTGRES_USER=myuser
ENV POSTGRES_PASSWORD=mypassword

# Expose PostgreSQL port
EXPOSE 5432

# Command to run PostgreSQL
CMD ["postgres"]
"""

if __name__ == "__main__":
    setup()
