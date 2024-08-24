# src/root_bricks/cli/interactive.py

import logging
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

        project_name = _get_user_input("Enter the project name: ", str, non_empty=True)

        frontend_choices = ['React', 'Angular', 'Vue', 'Base']
        backend_choices = ['Django', 'Flask', 'Express', 'Spring', 'PHP']
        database_choices = ['PostgreSQL', 'MySQL', 'SQLite', 'MongoDB']
        environment_choices = ['development', 'production']

        frontend_choice = _get_user_choice("Frontend Options", frontend_choices)
        backend_choice = _get_user_choice("Backend Options", backend_choices)
        database_choice = _get_user_choice("Database Options", database_choices)
        environment_choice = _get_user_choice("Environment Options", environment_choices)

        details = {
            'project_name': project_name,
            'frontend': frontend_choice,
            'backend': backend_choice,
            'database': database_choice,
            'environment': environment_choice
        }

        logging.debug(f"Project details gathered: {details}")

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

if __name__ == "__main__":
    interactive_setup()
