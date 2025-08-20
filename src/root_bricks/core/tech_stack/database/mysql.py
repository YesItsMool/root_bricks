# src/root_bricks/core/tech_stack/database/mysql.py

import subprocess
import os
import logging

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

def setup(details: dict | None = None):
    """
    Sets up a MySQL instance by ensuring MySQL is installed and
    creates a basic MySQL configuration file.

    Args:
        details (dict): A dictionary containing project details such as project name and environment.

    Raises:
        MySQLSetupError: If MySQL setup fails.
    """
    try:
        logging.info("Starting MySQL setup...")

        # Step 1: Check if MySQL is installed
        _check_mysql_installed()

        # Step 2: Create a basic MySQL configuration file
        if details is None:
            details = {"project_name": "default"}
        _create_mysql_configuration(details)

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
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        logging.error("MySQL is not installed or not found in PATH.")
        raise MySQLSetupError(
            "MySQL is not installed or not found in PATH. "
            "See https://dev.mysql.com/doc/ for installation instructions."
        ) from e

def _create_mysql_configuration(details):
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

# Custom MySQL Configurations
sql_mode        = NO_ENGINE_SUBSTITUTION,STRICT_TRANS_TABLES
"""

        # Use user directory if no root privileges
        if os.geteuid() != 0:
            user_config_dir = os.path.expanduser(f"~/{details['project_name']}/mysql")
            os.makedirs(user_config_dir, exist_ok=True)
            config_path = os.path.join(user_config_dir, 'mysql.cnf')
            logging.warning(f"No root privileges. Using user directory for MySQL configuration: {config_path}")
        else:
            config_path = '/etc/mysql/conf.d/mysql.cnf'

        with open(config_path, 'w') as config_file:
            config_file.write(config_content)
        logging.info(f"MySQL configuration file created successfully at {config_path}.")

    except PermissionError as e:
        logging.error(f"Permission denied: {str(e)}. Please run the script with elevated privileges (e.g., sudo).")
        raise MySQLSetupError("Failed to create MySQL configuration file due to permission error.") from e
    except Exception as e:
        logging.error(f"Failed to create MySQL configuration file: {str(e)}")
        raise MySQLSetupError("Failed to create MySQL configuration file.") from e

def docker_configuration():
    """Return Dockerfile content for MySQL."""
    logging.info("Creating Dockerfile content for MySQL...")
    return """
FROM mysql:latest
EXPOSE 3306
CMD [\"mysqld\"]
"""

if __name__ == "__main__":
    # Example usage for testing the MySQL setup
    details = {
        'project_name': 'myflaskapp',
        'environment': 'development'
    }
    setup(details)
