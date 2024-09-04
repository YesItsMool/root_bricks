import sys
import os
import logging
import subprocess
# Add the project root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.root_bricks.core.project_generator import generate_project, ProjectGenerationError

# Setup logging configuration
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("interactive_setup.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

def interactive_setup():
    """
    Guides the user through an interactive project setup.
    """
    try:
        logging.info("Starting interactive setup...")

        # Collect project details from the user
        project_name = _get_user_input("Enter the project name: ", str, non_empty=True)

        # Define choices for frontend, backend, database, and environment
        frontend_choices = ['React', 'Angular', 'Vue', 'Base']
        backend_choices = ['Django', 'Flask', 'Express', 'Spring', 'PHP']
        database_choices = ['PostgreSQL', 'MySQL', 'SQLite', 'MongoDB']
        environment_choices = ['development', 'production']

        # Get user choices for each option
        frontend_choice = _get_user_choice("Frontend Options", frontend_choices)
        backend_choice = _get_user_choice("Backend Options", backend_choices)
        database_choice = _get_user_choice("Database Options", database_choices)
        environment_choice = _get_user_choice("Environment Options", environment_choices)

        # Debug mode is set to True by default
        debug_choice = True

        # Determine backend language based on backend choice
        backend_language = determine_backend_language(backend_choice)

        # Set default database configuration details
        default_db_settings = {
            'PostgreSQL': {
                'database_name': 'default_db',
                'database_user': 'default_user',
                'database_password': 'default_pass',
                'database_host': 'localhost',
                'database_port': '5432'
            },
            'MySQL': {
                'database_name': 'default_db',
                'database_user': 'default_user',
                'database_password': 'default_pass',
                'database_host': 'localhost',
                'database_port': '3306'
            },
            'SQLite': {
                'database_name': 'db.sqlite3',
                'database_user': '',
                'database_password': '',
                'database_host': '',
                'database_port': ''
            },
            'MongoDB': {
                'database_name': 'default_db',
                'database_user': '',
                'database_password': '',
                'database_host': 'localhost',
                'database_port': '27017'
            }
        }

        # Use default values for database configuration
        db_details = default_db_settings[database_choice]

        # Prepare project details dictionary
        details = {
            'project_name': project_name,
            'frontend': frontend_choice,
            'backend': backend_choice,
            'database': database_choice,
            'debug': debug_choice,
            'environment': environment_choice,
            'backend_language': backend_language,
            'database_name': db_details['database_name'],
            'database_user': db_details['database_user'],
            'database_password': db_details['database_password'],
            'database_host': db_details['database_host'],
            'database_port': db_details['database_port']
        }

        logging.debug(f"Project details gathered: {details}")

        # Generate the project with the collected details
        generate_project(details)
        logging.info("Project generation completed successfully.")

    except ProjectGenerationError as e:
        logging.error(f"Project generation failed: {e}")
        raise SystemExit(1)  # Exit with error code 1

    except Exception as e:
        logging.exception("An unexpected error occurred during interactive setup.")
        raise SystemExit(1)  # Exit with error code 1

def _get_user_input(prompt, input_type=str, non_empty=False):
    """
    Helper function to get user input and ensure it's of the correct type and not empty.

    Args:
        prompt (str): The prompt message to display.
        input_type (type): The expected type of the input.
        non_empty (bool): If True, ensures the input is not empty.

    Returns:
        The user input casted to the specified type.
    """
    while True:
        user_input = input(prompt).strip()
        if non_empty and not user_input:
            print("This field cannot be empty. Please try again.")
            continue
        try:
            return input_type(user_input)
        except ValueError:
            print(f"Invalid input. Please enter a valid {input_type.__name__}.")

def _get_user_choice(prompt, choices):
    """
    Helper function to display a list of choices and get the user's selection.

    Args:
        prompt (str): The prompt message to display.
        choices (list): A list of options to choose from.

    Returns:
        The user's selected choice.
    """
    print(f"\n{prompt}:")
    for idx, choice in enumerate(choices, start=1):
        print(f"{idx}. {choice}")

    while True:
        try:
            selection = int(input(f"Select an option (1-{len(choices)}): "))
            if 1 <= selection <= len(choices):
                return choices[selection - 1]
            else:
                print(f"Please enter a number between 1 and {len(choices)}.")
        except ValueError:
            print("Invalid input. Please enter a number.")

def determine_backend_language(backend: str) -> str:
    """
    Determines the backend language based on the backend framework.

    Args:
        backend (str): The backend framework selected.

    Returns:
        str: The programming language used by the backend framework.
    """
    if backend in ["Django", "Flask"]:
        return "python"
    elif backend == "Express":
        return "javascript"
    elif backend == "Spring":
        return "java"
    elif backend == "PHP":
        return "php"
    else:
        logging.warning(f"Unknown backend: {backend}")
        return ""

if __name__ == "__main__":
    interactive_setup()
