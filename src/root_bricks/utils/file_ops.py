# src/root_bricks/utils/file_ops.py

import os
import shutil
import logging

logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("file_operations.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

class FileOpsError(Exception):
    """Custom exception for file operations errors."""
    pass

def create_project_structure(details: dict):
    """
    Creates the base project directory structure based on the selected frontend, backend, and database technologies.
    
    Args:
        details (dict): A dictionary containing project details such as type, frontend, backend, and database.
    
    Raises:
        FileOpsError: If any directory creation fails.
    """
    logging.info("Starting project structure creation...")
    
    try:
        base_directories = []

        # Create frontend structure
        if details['frontend'] != 'None':
            base_directories.append('frontend')
            create_frontend_structure(details['frontend'])

        # Create backend structure
        if details['backend'] != 'None':
            base_directories.append('backend')
            create_backend_structure(details['backend'], details['project_name'])

        # Create database configuration
        if details['database'] != 'None':
            base_directories.append('backend')
            create_database_structure(details['database'])

        # Create base directories
        for directory in base_directories:
            os.makedirs(directory, exist_ok=True)
            logging.info(f"Created directory: {directory}")
        
        logging.info("Project structure creation completed successfully.")
    except Exception as e:
        logging.error(f"Error during project structure creation: {str(e)}")
        raise FileOpsError(f"Error during project structure creation: {str(e)}") from e

def create_frontend_structure(frontend: str):
    """
    Creates the directory structure for the selected frontend technology.

    Args:
        frontend (str): The selected frontend technology.
    
    Raises:
        FileOpsError: If directory creation fails.
    """
    try:
        if frontend == 'React':
            os.makedirs(os.path.join('frontend', 'src'), exist_ok=True)
            os.makedirs(os.path.join('frontend', 'public'), exist_ok=True)
            logging.info("Created React project structure.")

        elif frontend == 'Angular':
            os.makedirs(os.path.join('frontend', 'src', 'app'), exist_ok=True)
            os.makedirs(os.path.join('frontend', 'src', 'environments'), exist_ok=True)
            logging.info("Created Angular project structure.")

        elif frontend == 'Vue':
            os.makedirs(os.path.join('frontend', 'src'), exist_ok=True)
            os.makedirs(os.path.join('frontend', 'public'), exist_ok=True)
            logging.info("Created Vue project structure.")
        
        elif frontend == 'Base':
            os.makedirs('frontend', exist_ok=True)
            logging.info("Created Base frontend structure.")
        
        else:
            logging.warning(f"Unknown frontend: {frontend}")
            raise FileOpsError(f"Unknown frontend: {frontend}")
    except Exception as e:
        logging.error(f"Error creating frontend structure for {frontend}: {str(e)}")
        raise FileOpsError(f"Error creating frontend structure for {frontend}.") from e

def create_backend_structure(backend: str, project_name: str):
    """
    Creates the directory structure for the selected backend technology.

    Args:
        backend (str): The selected backend technology.
        project_name (str): The project name, used for creating Django-specific directories.
    
    Raises:
        FileOpsError: If directory creation fails.
    """
    try:
        if backend == 'Django':
            os.makedirs(os.path.join('backend', project_name), exist_ok=True)
            os.makedirs(os.path.join('backend', 'templates'), exist_ok=True)
            os.makedirs(os.path.join('backend', 'static'), exist_ok=True)
            logging.info("Created Django project structure.")
        
        elif backend == 'Flask':
            os.makedirs(os.path.join('backend', 'app'), exist_ok=True)
            os.makedirs(os.path.join('backend', 'templates'), exist_ok=True)
            os.makedirs(os.path.join('backend', 'static'), exist_ok=True)
            logging.info("Created Flask project structure.")
        
        elif backend == 'Express':
            os.makedirs(os.path.join('backend', 'routes'), exist_ok=True)
            os.makedirs(os.path.join('backend', 'models'), exist_ok=True)
            os.makedirs(os.path.join('backend', 'controllers'), exist_ok=True)
            logging.info("Created Express project structure.")
        
        elif backend == 'Spring':
            os.makedirs(os.path.join('backend', 'src', 'main', 'java'), exist_ok=True)
            os.makedirs(os.path.join('backend', 'src', 'main', 'resources'), exist_ok=True)
            logging.info("Created Spring Boot project structure.")
        
        elif backend == 'PHP':
            os.makedirs(os.path.join('backend', 'src'), exist_ok=True)
            os.makedirs(os.path.join('backend', 'public'), exist_ok=True)
            logging.info("Created PHP project structure.")
        
        else:
            logging.warning(f"Unknown backend: {backend}")
            raise FileOpsError(f"Unknown backend: {backend}")
    except Exception as e:
        logging.error(f"Error creating backend structure for {backend}: {str(e)}")
        raise FileOpsError(f"Error creating backend structure for {backend}.") from e

def create_database_structure(database: str):
    """
    Sets up the database configuration file within the backend directory.

    Args:
        database (str): The selected database technology.
    
    Raises:
        FileOpsError: If configuration file creation fails.
    """
    logging.info(f"Setting up database configuration for {database}...")
    
    try:
        if database == "PostgreSQL":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# PostgreSQL configuration\n")
            logging.info("Created PostgreSQL database configuration.")
        
        elif database == "MySQL":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# MySQL configuration\n")
            logging.info("Created MySQL database configuration.")
        
        elif database == "SQLite":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# SQLite configuration\n")
            logging.info("Created SQLite database configuration.")
        
        elif database == "MongoDB":
            with open(os.path.join('backend', 'database_config.py'), 'w') as db_file:
                db_file.write("# MongoDB configuration\n")
            with open(os.path.join('backend', 'connection.js'), 'w') as connection_file:
                connection_file.write("// MongoDB connection script\n")
            logging.info("Created MongoDB database configuration.")
        
        else:
            logging.warning(f"Unknown database: {database}")
            raise FileOpsError(f"Unknown database: {database}")
    except Exception as e:
        logging.error(f"Failed to set up database configuration for {database}: {str(e)}")
        raise FileOpsError(f"Failed to set up database configuration for {database}.") from e

def link_frontend_backend(frontend: str, backend: str):
    """
    Links the frontend and backend directories in a meaningful way, depending on the chosen technologies.
    
    Args:
        frontend (str): The selected frontend technology.
        backend (str): The selected backend technology.
    
    Raises:
        FileOpsError: If linking fails.
    """
    logging.info(f"Linking frontend '{frontend}' with backend '{backend}'...")
    
    try:
        if frontend.lower() == 'react' and backend.lower() == 'django':
            react_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(react_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:8000";\n')
            logging.info("Linked React frontend with Django backend.")
        
        elif frontend.lower() == 'angular' and backend.lower() == 'flask':
            angular_config_path = os.path.join('frontend', 'src', 'environments', 'environment.ts')
            with open(angular_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:5000";\n')
            logging.info("Linked Angular frontend with Flask backend.")
        
        elif frontend.lower() == 'vue' and backend.lower() == 'express':
            vue_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(vue_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:3000";\n')
            logging.info("Linked Vue frontend with Express backend.")

        # Linking Vue with Django
        elif frontend.lower() == 'vue' and backend.lower() == 'django':
            vue_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(vue_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:8000";\n')
            logging.info("Linked Vue frontend with Django backend.")
        
        # Linking React with Flask
        elif frontend.lower() == 'react' and backend.lower() == 'flask':
            react_config_path = os.path.join('frontend', 'src', 'config.js')
            with open(react_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:5000";\n')
            logging.info("Linked React frontend with Flask backend.")
        
        # Linking Angular with Express
        elif frontend.lower() == 'angular' and backend.lower() == 'express':
            angular_config_path = os.path.join('frontend', 'src', 'environments', 'environment.ts')
            with open(angular_config_path, 'a') as config_file:
                config_file.write(f'\nexport const API_URL = "http://localhost:3000";\n')
            logging.info("Linked Angular frontend with Express backend.")
        
        # Linking Base with Django
        elif frontend.lower() == 'base' and backend.lower() == 'django':
            logging.info("No special linking required for Base frontend with Django backend.")
        
        # Linking Base with Flask
        elif frontend.lower() == 'base' and backend.lower() == 'flask':
            logging.info("No special linking required for Base frontend with Flask backend.")
        
        # Linking Base with Express
        elif frontend.lower() == 'base' and backend.lower() == 'express':
            logging.info("No special linking required for Base frontend with Express backend.")
        
        # Linking Base with Spring Boot
        elif frontend.lower() == 'base' and backend.lower() == 'spring':
            logging.info("No special linking required for Base frontend with Spring backend.")
        
        # Linking Base with PHP
        elif frontend.lower() == 'base' and backend.lower() == 'php':
            logging.info("No special linking required for Base frontend with PHP backend.")

        # Add more combinations as needed
        else:
            logging.warning(f"Linking for {frontend} frontend with {backend} backend is not implemented.")
            raise FileOpsError(f"Linking for {frontend} frontend with {backend} backend is not implemented.")
    
    except Exception as e:
        logging.error(f"Failed to link frontend '{frontend}' with backend '{backend}': {str(e)}")
        raise FileOpsError(f"Failed to link frontend '{frontend}' with backend '{backend}'.") from e

# Utility functions
def safe_copy_file(src, dest):
    """Safely copies a file to a destination, checking if the destination already exists."""
    try:
        if os.path.exists(dest):
            shutil.move(dest, dest + '.backup')
            logging.info(f"Backup of {dest} created.")
        shutil.copy2(src, dest)
        logging.info(f"Copied file from {src} to {dest}.")
    except Exception as e:
        logging.error(f"Failed to copy file from {src} to {dest}: {str(e)}")
        raise FileOpsError(f"Failed to copy file from {src} to {dest}.") from e

def safe_move_directory(src, dest):
    """Safely moves a directory to a destination."""
    try:
        if os.path.exists(dest):
            shutil.move(dest, dest + '.backup')
            logging.info(f"Backup of {dest} directory created.")
        shutil.move(src, dest)
        logging.info(f"Moved directory from {src} to {dest}.")
    except Exception as e:
        logging.error(f"Failed to move directory from {src} to {dest}: {str(e)}")
        raise FileOpsError(f"Failed to move directory from {src} to {dest}.") from e

def delete_directory(directory: str):
    """Deletes a directory safely."""
    try:
        if os.path.exists(directory):
            shutil.rmtree(directory)
            logging.info(f"Deleted directory: {directory}")
    except Exception as e:
        logging.error(f"Failed to delete directory {directory}: {str(e)}")
        raise FileOpsError(f"Failed to delete directory {directory}.") from e

if __name__ == "__main__":
    # Example usage of the file operations
    details = {
        'project_name': 'MyProject',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL'
    }
    create_project_structure(details)
    link_frontend_backend(details['frontend'], details['backend'])
