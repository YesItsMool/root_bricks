import logging
import os
from src.root_bricks.core.project_generator import generate_project

# Setup logging configuration
logging.basicConfig(
    level=logging.DEBUG,  # Changed to DEBUG for more granular logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("project_setup.log"),  # Log to a file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

class ProjectSetupError(Exception):
    """Custom exception class for project setup errors."""
    pass

def interactive_setup():
    """
    Guides the user through an interactive project setup process.

    Collects user inputs for project name, frontend, backend, database, and environment,
    then triggers the project generation process based on the provided details.
    """
    logging.info("Starting interactive setup...")

    try:
        project_name = input("Enter the project name: ").strip()
        if not project_name:
            raise ProjectSetupError("Project name cannot be empty.")

        frontend_choice = _get_user_choice(
            "Frontend", ['React', 'Angular', 'Vue', 'Base'])
        backend_choice = _get_user_choice(
            "Backend", ['Django', 'Flask', 'Express', 'Spring', 'PHP'])
        database_choice = _get_user_choice(
            "Database", ['PostgreSQL', 'MySQL', 'SQLite', 'MongoDB'])
        environment_choice = _get_user_choice(
            "Environment", ['development', 'production'])

        details = {
            'project_name': project_name,
            'frontend': frontend_choice,
            'backend': backend_choice,
            'database': database_choice,
            'environment': environment_choice
        }

        logging.debug(f"Project setup details: {details}")
        
        generate_project(details)
        logging.info("Project setup completed successfully.")

    except ProjectSetupError as e:
        logging.error(f"Setup failed: {e}")
    except Exception as e:
        logging.exception("An unexpected error occurred during setup.")

def _get_user_choice(category, choices):
    """
    Helper function to prompt user for a choice from a list of options.

    Args:
        category (str): The category name to display (e.g., "Frontend").
        choices (list): A list of string options to choose from.

    Returns:
        str: The selected choice from the list.
    """
    logging.debug(f"Prompting user for {category} selection...")
    
    print(f"\n{category} Options:")
    for idx, choice in enumerate(choices, start=1):
        print(f"{idx}. {choice}")

    try:
        choice_idx = int(input(f"Select {category.lower()} (1-{len(choices)}): ")) - 1
        if choice_idx not in range(len(choices)):
            raise ProjectSetupError(f"Invalid {category.lower()} selection.")
        return choices[choice_idx]
    except (ValueError, IndexError) as e:
        raise ProjectSetupError(f"Invalid input for {category.lower()}.") from e

if __name__ == "__main__":
    interactive_setup()
