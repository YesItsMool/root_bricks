# src/root_bricks/core/tech_stack/database/sqlite.py

import logging
import os

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("sqlite_setup.log"),
        logging.StreamHandler()
    ]
)

class SQLiteSetupError(Exception):
    """Custom exception for errors during SQLite setup."""
    pass

def setup(database_path="database.sqlite3"):
    """
    Sets up an SQLite database by creating the database file if it doesn't exist.

    Args:
        database_path (str): The path to the SQLite database file.

    Raises:
        SQLiteSetupError: If there is an issue creating the database file.
    """
    try:
        logging.info(f"Setting up SQLite database at {database_path}...")

        # Step 1: Create the SQLite database file if it does not exist
        if not os.path.exists(database_path):
            _create_sqlite_database(database_path)
        else:
            logging.info(f"SQLite database already exists at {database_path}.")

        logging.info("SQLite setup completed successfully.")
    except Exception as e:
        logging.error(f"Failed to set up SQLite: {str(e)}")
        raise SQLiteSetupError(f"Failed to set up SQLite: {str(e)}") from e

def _create_sqlite_database(database_path):
    """Creates an empty SQLite database file."""
    try:
        logging.info(f"Creating SQLite database at {database_path}...")
        with open(database_path, 'w') as db_file:
            pass  # Just creating an empty file
        logging.info(f"SQLite database created at {database_path}.")
    except Exception as e:
        logging.error(f"Failed to create SQLite database at {database_path}: {str(e)}")
        raise SQLiteSetupError(f"Failed to create SQLite database at {database_path}.") from e

def docker_configuration(database_path="database.sqlite3"):
    """
    Returns Dockerfile configuration for SQLite.

    Args:
        database_path (str): The path to the SQLite database file.

    Returns:
        str: Dockerfile content for SQLite.
    """
    logging.info("Creating Dockerfile content for SQLite...")
    return f"""
# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Copy the SQLite database file into the container
COPY {database_path} /app/{database_path}

# Expose the necessary ports (if applicable)
EXPOSE 8000

# Command to run the application
CMD ["python", "app.py"]
"""

if __name__ == "__main__":
    setup()
