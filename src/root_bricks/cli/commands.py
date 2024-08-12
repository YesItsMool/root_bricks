import typer
import logging
from root_bricks.cli.interactive import gather_project_details
from root_bricks.core.project_generator import generate_project
from root_bricks.utils.env_setup import setup_environment
from root_bricks.utils.template_renderer import render_project_templates
from root_bricks.utils.error_handler import handle_error

app = typer.Typer()

@app.command()
def create_project():
    """Create a new project with an interactive setup."""
    logging.info("Starting interactive project setup")
    try:
        project_details = gather_project_details()
        logging.info(f"Project details gathered: {project_details}")
        
        setup_environment(project_details)
        logging.info("Environment setup completed")

        render_project_templates(project_details)
        logging.info("Project templates rendered successfully")

        generate_project(project_details)
        logging.info("Project generation completed successfully")

    except Exception as e:
        handle_error(e)
        typer.echo("An error occurred during project creation.")
    else:
        typer.echo("Project created successfully.")
    finally:
        logging.info("Project creation process finished")

if __name__ == "__main__":
    app()
