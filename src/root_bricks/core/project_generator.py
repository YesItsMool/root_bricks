# src/root_bricks/core/project_generator.py

import logging
from root_bricks.utils.env_setup import EnvironmentSetupError, setup_environment
from root_bricks.utils.template_renderer import render_project_templates
from root_bricks.utils.file_ops import create_project_structure, link_frontend_backend

# Setup logging configuration
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("project_generation.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

# Define the custom exception class
class ProjectGenerationError(Exception):
    """Custom exception class for project generation errors."""
    pass

def generate_project(details: dict):
    """
    Orchestrates the entire project generation process.

    Args:
        details (dict): Project details containing frontend, backend, database, and environment choices.
    """
    try:
        logging.info("Starting project generation process...")
        logging.debug(f"Project details: {details}")

        # Step 1: Validate the provided details
        _validate_details(details)
        _apply_defaults(details)

        # Step 2: Create the project directory structure based on the selected stack
        create_project_structure(details)

        # Step 3: Setup the environment, including virtual environments, database, and Docker configuration
        try:
            setup_environment(details)
        except EnvironmentSetupError as env_error:
            logging.error(f"Continuing after environment setup error: {env_error}")

        # Step 4: Render the required templates, including configuration files for the selected tech stack
        render_project_templates(details)

        # Step 5: Link frontend and backend components to ensure smooth integration
        link_frontend_backend(details['frontend'], details['backend'], details['project_name'])

        logging.info("Project generation completed successfully.")

    except ProjectGenerationError as e:
        logging.error(f"Project generation failed due to validation error: {e}")
        raise
    except Exception as e:
        logging.exception("An unexpected error occurred during project generation.")
        raise

def _apply_defaults(details):
    """Fill in defaults downstream steps require but the CLI doesn't ask for.

    The non-interactive CLI only collects project_name/frontend/backend/
    database/environment, while template rendering and backend setup also
    need backend_language, debug and database_* settings (the interactive
    flow supplies its own values, which setdefault preserves).
    """
    backend_language = {
        'django': 'python', 'flask': 'python',
        'express': 'javascript', 'spring': 'java', 'php': 'php',
    }.get((details.get('backend') or '').lower(), '')
    details.setdefault('backend_language', backend_language)
    details.setdefault('debug', details.get('environment') != 'production')
    details.setdefault('secret_key', 'change-me-in-production')
    details.setdefault('allowed_hosts', ['localhost', '127.0.0.1'])
    db_defaults = {
        'PostgreSQL': ('default_db', 'default_user', 'default_pass', 'localhost', '5432'),
        'MySQL': ('default_db', 'default_user', 'default_pass', 'localhost', '3306'),
        'SQLite': ('db.sqlite3', '', '', '', ''),
        'MongoDB': ('default_db', '', '', 'localhost', '27017'),
    }.get(details.get('database'), ('default_db', '', '', 'localhost', ''))
    for key, value in zip(
        ('database_name', 'database_user', 'database_password',
         'database_host', 'database_port'), db_defaults):
        details.setdefault(key, value)


def _validate_details(details):
    """
    Validates the project details to ensure all required information is provided.

    Args:
        details (dict): The project details to validate.

    Raises:
        ProjectGenerationError: If any required detail is missing or invalid.
    """
    required_keys = ['project_name', 'frontend', 'backend', 'database', 'environment']
    missing_keys = [key for key in required_keys if key not in details]

    if missing_keys:
        raise ProjectGenerationError(f"Missing required project details: {', '.join(missing_keys)}")

    if not details['project_name'].strip():
        raise ProjectGenerationError("Project name cannot be empty.")

    logging.debug("Project details validated successfully.")

# Example usage
if __name__ == "__main__":
    details = {
        'project_name': 'MyProject',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'environment': 'production'
    }
    generate_project(details)
