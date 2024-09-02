import argparse
import logging
import sys
import os

# Add the project root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from src.root_bricks.core.project_generator import generate_project, ProjectGenerationError

# Setup logging configuration
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("command_execution.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

def main():
    """
    Main function to parse command-line arguments and generate a full-stack project based on user inputs.
    """
    try:
        parser = argparse.ArgumentParser(description="Generate a full-stack project.")
        parser.add_argument('--project_name', type=str, required=True, help="Name of the project")
        parser.add_argument('--frontend', type=str, choices=['React', 'Angular', 'Vue', 'Base'], required=True, help="Frontend technology")
        parser.add_argument('--backend', type=str, choices=['Django', 'Flask', 'Express', 'Spring', 'PHP'], required=True, help="Backend technology")
        parser.add_argument('--database', type=str, choices=['PostgreSQL', 'MySQL', 'SQLite', 'MongoDB'], required=True, help="Database technology")
        parser.add_argument('--environment', type=str, choices=['development', 'production'], default='development', help="Environment type")

        args = parser.parse_args()

        # Log the command-line arguments for debugging
        logging.debug(f"Parsed arguments: {args}")

        # Prepare project details dictionary
        details = {
            'project_name': args.project_name,
            'frontend': args.frontend,
            'backend': args.backend,
            'database': args.database,
            'environment': args.environment
        }

        # Generate the project based on the parsed arguments
        generate_project(details)

    except ProjectGenerationError as e:
        logging.error(f"Project generation failed: {e}")
        raise SystemExit(1)  # Exit with error code 1

    except Exception as e:
        logging.exception("An unexpected error occurred during command execution.")
        raise SystemExit(1)  # Exit with error code 1

if __name__ == "__main__":
    main()
