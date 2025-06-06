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
        project_dir = details['project_name']
        base_directories = []

         # Create frontend structure
        if details['frontend'] and details['frontend'].lower() != 'none':
            base_directories.append(os.path.join(project_dir, 'frontend'))
            create_frontend_structure(details['frontend'], project_dir,details['backend'])

        # Create backend structure
        if details['backend'] and details['backend'].lower() != 'none':
            base_directories.append(os.path.join(project_dir, 'backend'))
            create_backend_structure(details['backend'], project_dir)

        # Create database configuration
        if details['database'] and details['database'].lower() != 'none':
            base_directories.append(os.path.join(project_dir, 'backend'))  # Assuming database config goes under backend
            # Corrected call to pass both arguments
            create_database_structure(details['database'], project_dir)


        # Create base directories
        for directory in base_directories:
            os.makedirs(directory, exist_ok=True)
            logging.info(f"Created directory: {directory}")
        
        logging.info("Project structure creation completed successfully.")
    except Exception as e:
        logging.error(f"Error during project structure creation: {str(e)}")
        raise FileOpsError(f"Error during project structure creation: {str(e)}") from e

def create_frontend_structure(frontend: str, project_dir: str,backend: str):
    """
    Creates the directory structure for the selected frontend technology.

    Args:
        frontend (str): The selected frontend technology.
        project_dir (str): Path to the root directory for the project files.
        backend (str): Backend technology used to determine folder locations.

    Raises:
        FileOpsError: If directory creation fails.
    """
    try:
        frontend_dir = os.path.join(project_dir, 'frontend')
        frontend_lower = frontend.lower()
        backend_lower = backend.lower()
        if frontend.lower() == 'react':
            # Clean or use the existing frontend directory
            if os.path.exists(frontend_dir) and os.listdir(frontend_dir):
                logging.info(f"Cleaning existing React frontend directory: {frontend_dir}")
                shutil.rmtree(frontend_dir)
                os.makedirs(frontend_dir)

        elif frontend_lower == 'angular':
            os.makedirs(os.path.join(project_dir, 'frontend', 'src', 'app'), exist_ok=True)
            os.makedirs(os.path.join(project_dir, 'frontend', 'src', 'environments'), exist_ok=True)
            logging.info("Created Angular project structure.")

        elif frontend_lower == 'vue':
            os.makedirs(os.path.join(project_dir, 'frontend', 'src'), exist_ok=True)
            os.makedirs(os.path.join(project_dir, 'frontend', 'public'), exist_ok=True)
            logging.info("Created Vue project structure.")
        
        elif frontend_lower == 'base':
            # Determine the correct location for Base frontend files based on backend
            if backend_lower == 'django':
                base_output_dir = os.path.join(project_dir, 'backend', 'templates')
                css_dir = os.path.join(project_dir, 'backend', 'static', 'css')
                js_dir = os.path.join(project_dir, 'backend', 'static', 'js')
            elif backend_lower == 'flask':
                base_output_dir = os.path.join(project_dir, 'backend', 'app', 'templates')
                css_dir = os.path.join(project_dir, 'backend', 'app', 'static', 'css')
                js_dir = os.path.join(project_dir, 'backend', 'app', 'static', 'js')
            elif backend_lower == 'express':
                base_output_dir = os.path.join(project_dir, 'frontend')
                css_dir = os.path.join(project_dir, 'frontend', 'css')
                js_dir = os.path.join(project_dir, 'frontend', 'js')
            elif backend_lower == 'spring':
                base_output_dir = os.path.join(project_dir, 'src', 'main', 'resources', 'templates')
                css_dir = os.path.join(project_dir, 'src', 'main', 'resources', 'static', 'css')
                js_dir = os.path.join(project_dir, 'src', 'main', 'resources', 'static', 'js')
            elif backend_lower == 'php':
                base_output_dir = os.path.join(project_dir, 'public')
                css_dir = os.path.join(project_dir, 'public', 'css')
                js_dir = os.path.join(project_dir, 'public', 'js')
            else:
                raise FileOpsError(f"Unsupported backend '{backend}' for Base frontend setup.")

            # Create directories for HTML, CSS, and JS
            os.makedirs(base_output_dir, exist_ok=True)
            os.makedirs(css_dir, exist_ok=True)
            os.makedirs(js_dir, exist_ok=True)

            logging.info("Created Base frontend structure in the correct location based on backend.")
        else:
            logging.warning(f"Unknown frontend: {frontend}")
            raise FileOpsError(f"Unknown frontend: {frontend}")
    except Exception as e:
        logging.error(f"Error creating frontend structure for {frontend}: {str(e)}")
        raise FileOpsError(f"Error creating frontend structure for {frontend}.") from e

def create_backend_structure(backend: str, project_dir: str):
    """
    Creates the directory structure for the selected backend technology.

    Args:
        backend (str): The selected backend technology.
        project_name (str): The project name, used for creating Django-specific directories.
    
    Raises:
        FileOpsError: If directory creation fails.
    """
    try:
        backend_lower = backend.lower()
        backend_dir = os.path.join(project_dir, 'backend')
        if backend_lower == 'django':
            os.makedirs(os.path.join(backend_dir, 'templates'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'static'), exist_ok=True)
            logging.info("Created Django project structure.")
        
        elif backend_lower == 'flask':
            os.makedirs(os.path.join(backend_dir, 'app', 'routes'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'app', 'models'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'app', 'middleware'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'app', 'services'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'app', 'templates'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'app', 'static', 'css'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'app', 'static', 'js'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'app', 'static', 'images'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'migrations', 'versions'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'tests'), exist_ok=True)
            # create_flask_files(backend_dir)
            logging.info("Created Flask project structure.")        
        elif backend_lower == 'express':
            os.makedirs(os.path.join(backend_dir, 'config'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'controllers'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'models'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'routes'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'middlewares'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'utils'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'tests'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'logs'), exist_ok=True)
            # create_express_files(backend_dir)
            logging.info("Created Express project structure.")        
        elif backend_lower == 'spring':
            os.makedirs(os.path.join(backend_dir, 'src', 'main', 'java', 'com', 'example', 'yourapplication', 'config'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'src', 'main', 'java', 'com', 'example', 'yourapplication', 'feature1'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'src', 'main', 'java', 'com', 'example', 'yourapplication', 'feature2'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'src', 'main', 'resources'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'src', 'test', 'java', 'com', 'example', 'yourapplication', 'feature1'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'src', 'test', 'java', 'com', 'example', 'yourapplication', 'feature2'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'src', 'test', 'resources'), exist_ok=True)
            os.makedirs(os.path.join(backend_dir, 'logs'), exist_ok=True)
            # create_spring_boot_files(backend_dir)
            logging.info("Created Spring Boot project structure.")
        
        elif backend_lower == 'php':
             
             os.makedirs(os.path.join(backend_dir, 'public'), exist_ok=True)
             os.makedirs(os.path.join(backend_dir, 'src', 'config'), exist_ok=True)
             os.makedirs(os.path.join(backend_dir, 'src', 'controllers'), exist_ok=True)
             os.makedirs(os.path.join(backend_dir, 'src', 'models'), exist_ok=True)
             os.makedirs(os.path.join(backend_dir, 'src', 'views'), exist_ok=True)
             os.makedirs(os.path.join(backend_dir, 'logs'), exist_ok=True)
            #  create_php_files(backend_dir)
             logging.info("Created PHP project structure.")
        
        else:
            logging.warning(f"Unknown backend: {backend}")
            raise FileOpsError(f"Unknown backend: {backend}")
    except Exception as e:
        logging.error(f"Error creating backend structure for {backend}: {str(e)}")
        raise FileOpsError(f"Error creating backend structure for {backend}.") from e

def create_database_structure(database: str, project_dir: str):
    """
    Sets up the database configuration file within the backend directory.

    Args:
        database (str): The selected database technology.
        project_dir (str): The base project directory.
    
    Raises:
        FileOpsError: If configuration file creation fails.
    """
    logging.info(f"Setting up database configuration for {database}...")
    
    try:
        backend_dir = os.path.join(project_dir, 'backend')
        os.makedirs(backend_dir, exist_ok=True)

        if database.lower() == "postgresql":
            with open(os.path.join(backend_dir, 'database_config.py'), 'w') as db_file:
                db_file.write("# PostgreSQL configuration\n")
            logging.info("Created PostgreSQL database configuration.")
        
        elif database.lower() == "mysql":
            with open(os.path.join(backend_dir, 'database_config.py'), 'w') as db_file:
                db_file.write("# MySQL configuration\n")
            logging.info("Created MySQL database configuration.")
        
        elif database.lower() == "sqlite":
            with open(os.path.join(backend_dir, 'database_config.py'), 'w') as db_file:
                db_file.write("# SQLite configuration\n")
            logging.info("Created SQLite database configuration.")
        
        elif database.lower() == "mongodb":
            with open(os.path.join(backend_dir, 'database_config.py'), 'w') as db_file:
                db_file.write("# MongoDB configuration\n")
            with open(os.path.join(backend_dir, 'connection.js'), 'w') as connection_file:
                connection_file.write("// MongoDB connection script\n")
            logging.info("Created MongoDB database configuration.")
        
        else:
            logging.warning(f"Unknown database: {database}")
            raise FileOpsError(f"Unknown database: {database}")
    except Exception as e:
        logging.error(f"Failed to set up database configuration for {database}: {str(e)}")
        raise FileOpsError(f"Failed to set up database configuration for {database}.") from e

# def link_frontend_backend(frontend: str, backend: str, project_dir: str):
#     """
#     Links the frontend and backend directories in a meaningful way, depending on the chosen technologies.
    
#     Args:
#         frontend (str): The selected frontend technology.
#         backend (str): The selected backend technology.
    
#     Raises:
#         FileOpsError: If linking fails.
#     """
#     logging.info(f"Linking frontend '{frontend}' with backend '{backend}'...")
    
#     try:
#         frontend_path=os.path.join(project_dir, 'frontend')
#         backend_path=os.path.join(project_dir, 'backend')

#         if frontend.lower() == 'react' and backend.lower() == 'django':
#             react_config_path = os.path.join(frontend_path, 'src', 'config.js')
#             with open(react_config_path, 'a') as config_file:
#                 config_file.write(f'\nexport const API_URL = "http://localhost:8000";\n')
#             logging.info("Linked React frontend with Django backend.")
        
#         elif frontend.lower() == 'angular' and backend.lower() == 'flask':
#             angular_config_path = os.path.join(frontend_path, 'src', 'environments', 'environment.ts')
#             with open(angular_config_path, 'a') as config_file:
#                 config_file.write(f'\nexport const API_URL = "http://localhost:5000";\n')
#             logging.info("Linked Angular frontend with Flask backend.")
        
#         elif frontend.lower() == 'vue' and backend.lower() == 'express':
#             vue_config_path = os.path.join(frontend_path, 'src', 'config.js')
#             with open(vue_config_path, 'a') as config_file:
#                 config_file.write(f'\nexport const API_URL = "http://localhost:3000";\n')
#             logging.info("Linked Vue frontend with Express backend.")

#         # Linking Vue with Django
#         elif frontend.lower() == 'vue' and backend.lower() == 'django':
#             vue_config_path = os.path.join(frontend_path, 'src', 'config.js')
#             with open(vue_config_path, 'a') as config_file:
#                 config_file.write(f'\nexport const API_URL = "http://localhost:8000";\n')
#             logging.info("Linked Vue frontend with Django backend.")
        
#         # Linking React with Flask
#         elif frontend.lower() == 'react' and backend.lower() == 'flask':
#             react_config_path = os.path.join(frontend_path, 'src', 'config.js')
#             with open(react_config_path, 'a') as config_file:
#                 config_file.write(f'\nexport const API_URL = "http://localhost:5000";\n')
#             logging.info("Linked React frontend with Flask backend.")
        
#         # Linking Angular with Express
#         elif frontend.lower() == 'angular' and backend.lower() == 'express':
#             angular_config_path = os.path.join(frontend_path, 'src', 'environments', 'environment.ts')
#             with open(angular_config_path, 'a') as config_file:
#                 config_file.write(f'\nexport const API_URL = "http://localhost:3000";\n')
#             logging.info("Linked Angular frontend with Express backend.")
        
#         # Linking Base with Django
#         elif frontend.lower() == 'base' and backend.lower() == 'django':
#             logging.info("No special linking required for Base frontend with Django backend.")
        
#         # Linking Base with Flask
#         elif frontend.lower() == 'base' and backend.lower() == 'flask':
#             logging.info("No special linking required for Base frontend with Flask backend.")
        
#         # Linking Base with Express
#         elif frontend.lower() == 'base' and backend.lower() == 'express':
#             logging.info("No special linking required for Base frontend with Express backend.")
        
#         # Linking Base with Spring Boot
#         elif frontend.lower() == 'base' and backend.lower() == 'spring':
#             logging.info("No special linking required for Base frontend with Spring backend.")
        
#         # Linking Base with PHP
#         elif frontend.lower() == 'base' and backend.lower() == 'php':
#             logging.info("No special linking required for Base frontend with PHP backend.")

#         # Add more combinations as needed
#         else:
#             logging.warning(f"Linking for {frontend} frontend with {backend} backend is not implemented.")
#             raise FileOpsError(f"Linking for {frontend} frontend with {backend} backend is not implemented.")
    
#     except Exception as e:
#         logging.error(f"Failed to link frontend '{frontend}' with backend '{backend}': {str(e)}")
#         raise FileOpsError(f"Failed to link frontend '{frontend}' with backend '{backend}'.") from e
def link_frontend_backend(frontend: str, backend: str, project_name: str):
    """Links the frontend with the backend for the given project."""
    from .linking.angular_linking import link_angular
    from .linking.react_linking import link_react
    from .linking.vue_linking import link_vue
    from .linking.base_linking import link_base
    try:
        if frontend.lower() == "angular":
            link_angular(backend, project_name)
        elif frontend.lower() == "react":
            link_react(backend, project_name)
        elif frontend.lower() == "vue":
            link_vue(backend, project_name)
        elif frontend.lower() == "base":
            link_base(backend, project_name)
        else:
            raise FileOpsError(f"Linking for frontend '{frontend}' is not implemented.")
        
        logging.info(f"Linked {frontend} frontend with {backend} backend for project '{project_name}'.")
    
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
    link_frontend_backend(details['frontend'], details['backend'], details['project_name'])
    