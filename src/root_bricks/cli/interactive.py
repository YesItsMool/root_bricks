import typer
import logging

def select_project_type() -> str:
    try:
        project_type = typer.prompt('Select project type', 
                                    type=typer.Choice(['Web Development', 'Data Science', 'App Development']))
        logging.info(f"Project type selected: {project_type}")
        return project_type
    except typer.Abort:
        logging.error("User aborted the project type selection")
        typer.echo("Selection aborted.")
        raise
    except Exception as e:
        logging.error(f"Error during project type selection: {str(e)}")
        typer.echo(f"Error: {str(e)}")
        raise

def select_frontend() -> str:
    try:
        frontend = typer.prompt('Select frontend technology', 
                                type=typer.Choice(['React', 'Angular', 'Vue', 'None']))
        logging.info(f"Frontend selected: {frontend}")
        return frontend
    except typer.Abort:
        logging.error("User aborted the frontend selection")
        typer.echo("Selection aborted.")
        raise
    except Exception as e:
        logging.error(f"Error during frontend selection: {str(e)}")
        typer.echo(f"Error: {str(e)}")
        raise

def select_backend() -> str:
    try:
        backend = typer.prompt('Select backend technology', 
                               type=typer.Choice(['Django', 'Flask', 'FastAPI', 'Express', 'Spring', 'None']))
        logging.info(f"Backend selected: {backend}")
        return backend
    except typer.Abort:
        logging.error("User aborted the backend selection")
        typer.echo("Selection aborted.")
        raise
    except Exception as e:
        logging.error(f"Error during backend selection: {str(e)}")
        typer.echo(f"Error: {str(e)}")
        raise

def select_database() -> str:
    try:
        database = typer.prompt('Select database', 
                                 type=typer.Choice(['MongoDB', 'MySQL', 'PostgreSQL', 'SQLite', 'None']))
        logging.info(f"Database selected: {database}")
        return database
    except typer.Abort:
        logging.error("User aborted the database selection")
        typer.echo("Selection aborted.")
        raise
    except Exception as e:
        logging.error(f"Error during database selection: {str(e)}")
        typer.echo(f"Error: {str(e)}")
        raise

def gather_project_details() -> dict:
    try:
        project_details = {}
        
        project_details['type'] = select_project_type()

        if project_details['type'] == 'Web Development':
            project_details['frontend'] = select_frontend()
            project_details['backend'] = select_backend()
        elif project_details['type'] == 'App Development':
            project_details['frontend'] = select_frontend()
            project_details['backend'] = select_backend()
        elif project_details['type'] == 'Data Science':
            project_details['backend'] = 'None'  # Typically, no frontend in data science projects

        project_details['database'] = select_database()

        return project_details
    except Exception as e:
        logging.error(f"Error during project details gathering: {str(e)}")
        typer.echo(f"Error: {str(e)}")
        raise
