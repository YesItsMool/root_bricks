# src/root_bricks/core/tech_stack/database/sqlite.py

import os
import logging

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

def setup(details: dict):
    """
    Sets up an SQLite instance by ensuring the database file and configuration are correctly set up.

    Args:
        details (dict): A dictionary containing project details such as project name and environment.

    Raises:
        SQLiteSetupError: If SQLite setup fails.
    """
    try:
        logging.info("Starting SQLite setup...")
        # Extract project details
        project_name = details['project_name']
        db_path = os.path.join(project_name, 'backend', f"{project_name}.db")

        # Step 1: Create an SQLite database file if it doesn't exist
        _create_sqlite_database(db_path)

        logging.info(f"SQLite setup completed successfully for database at {db_path}.")
    except Exception as e:
        logging.error(f"Failed to set up SQLite: {str(e)}")
        raise SQLiteSetupError(f"Failed to set up SQLite: {str(e)}") from e

def _create_sqlite_database(db_path):
    """Creates an SQLite database file if it doesn't exist."""
    try:
        logging.info(f"Setting up SQLite database at {db_path}...")

        # Check if the database file exists, create if it doesn't
        if not os.path.exists(db_path):
            open(db_path, 'w').close()
            logging.info(f"Created SQLite database file at {db_path}.")
        else:
            logging.info(f"SQLite database file already exists at {db_path}.")
    except Exception as e:
        logging.error(f"Failed to create SQLite database file: {str(e)}")
        raise SQLiteSetupError("Failed to create SQLite database file.") from e

if __name__ == "__main__":
    # Example usage for testing the SQLite setup
    details = {
        'project_name': 'myflaskapp',
        'environment': 'development'
    }
    setup(details)
