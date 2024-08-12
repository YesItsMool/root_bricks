import os
import logging
from root_bricks.utils.file_ops import create_project_structure, link_frontend_backend

def generate_project(details: dict) -> None:
    try:
        # Create base project structure
        create_project_structure(details['type'])
        
        # If applicable, link frontend and backend
        if details.get('frontend') and details.get('backend'):
            link_frontend_backend(details['frontend'], details['backend'])

        # Additional logic for database setup, Dockerfile creation, etc.
        if details['database'] != 'None':
            logging.info(f"Setting up database: {details['database']}")
            # Database setup logic here

        logging.info("Project generation logic completed")
    except Exception as e:
        logging.error(f"Error during project generation: {str(e)}")
        raise
