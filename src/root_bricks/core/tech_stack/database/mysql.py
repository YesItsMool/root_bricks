# src/root_bricks/core/tech_stack/database/mysql.py

import subprocess
import logging
import os

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("mysql_setup.log"),
        logging.StreamHandler()
    ]
)

class MySQLSetupError(Exception):
    """Custom exception for errors during MySQL setup."""
    pass

def setup():
    """
    Sets up a MySQL instance by ensuring MySQL is installed and
    creates a basic MySQL configuration file.
    
    Raises:
        MySQLSetupError: If MySQL setup fails.
    """
    try:
        logging.info("Starting MySQL setup...")

        # Step 1: Check if MySQL is installed
        _check_mysql_installed()

        # Step 2: Create a basic MySQL configuration file
        _create_mysql_configuration()

        logging.info("MySQL setup completed successfully.")
    except Exception as e:
        logging.error(f"Failed to set up MySQL: {str(e)}")
        raise MySQLSetupError(f"Failed to set up MySQL: {str(e)}") from e

def _check_mysql_installed():
    """Checks if MySQL is installed."""
    try:
        logging.info("Checking if MySQL is installed...")
        subprocess.run(['mysql', '--version'], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        logging.info("MySQL is installed.")
    except subprocess.CalledProcessError as e:
        logging.error("MySQL is not installed.")
        raise MySQLSetupError("MySQL is not installed. Please install MySQL.") from e

def _create_mysql_configuration():
    """Creates a basic MySQL configuration file."""
    try:
        logging.info("Creating MySQL configuration file...")

        config_content = """
[mysqld]
user            = mysql
pid-file        = /var/run/mysqld/mysqld.pid
socket          = /var/run/mysqld/mysqld.sock
port            = 3306
basedir         = /usr
datadir         = /var/lib/mysql
tmpdir          = /tmp
lc-messages-dir = /usr/share/mysql
skip-external-locking

# Custom configuration
max_connections = 200
"""

        os.makedirs('/etc/mysql/conf.d', exist_ok=True)
        with open('/etc/mysql/conf.d/mysql.cnf', 'w') as config_file:
            config_file.write(config_content)
        logging.info("MySQL configuration file created successfully.")
    except Exception as e:
        logging.error(f"Failed to create MySQL configuration file: {str(e)}")
        raise MySQLSetupError("Failed to create MySQL configuration file.") from e

def docker_configuration():
    """
    Returns Dockerfile configuration for MySQL.

    Returns:
        str: Dockerfile content for MySQL.
    """
    logging.info("Creating Dockerfile content for MySQL...")
    return """
# Use the official MySQL image
FROM mysql:latest

# Set environment variables
ENV MYSQL_DATABASE=mydatabase
ENV MYSQL_USER=myuser
ENV MYSQL_PASSWORD=mypassword
ENV MYSQL_ROOT_PASSWORD=rootpassword

# Expose MySQL port
EXPOSE 3306

# Command to run MySQL
CMD ["mysqld"]
"""

if __name__ == "__main__":
    setup()
