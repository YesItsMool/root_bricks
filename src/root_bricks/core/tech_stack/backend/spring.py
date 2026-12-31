# src/root_bricks/core/tech_stack/backend/spring.py

import subprocess
import os
import logging
from root_bricks.utils.template_renderer import render_template

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("spring_setup.log"),
        logging.StreamHandler()
    ]
)

class SpringSetupError(Exception):
    """Custom exception for errors during Spring Boot setup."""
    pass

def setup(details: dict):
    """
    Sets up a Spring Boot project using the provided details.

    Args:
        details (dict): A dictionary containing project details such as project name, environment, and others.

    Raises:
        SpringSetupError: If the Spring Boot setup process fails.
    """
    try:
        logging.info(f"Starting Spring Boot setup for project: {details['project_name']}")

        # Step 1: Check if necessary tools (e.g., curl, Java, Maven) are installed
        _check_required_tools()

        # Step 2: Create the Spring Boot project structure
        _create_spring_project(details['project_name'])

        # Step 3: Render Spring-specific templates
        _render_spring_templates(details)

        # Step 4: Create Docker configuration for Spring Boot
        _create_docker_configuration(details)

        logging.info(f"Spring Boot setup completed successfully for project: {details['project_name']}")
    except Exception as e:
        logging.error(f"Failed to set up Spring Boot: {str(e)}")
        raise SpringSetupError(f"Failed to set up Spring Boot: {str(e)}") from e

def _check_required_tools():
    """Checks if necessary tools (e.g., curl, Java, Maven) are installed."""
    try:
        logging.info("Checking if required tools (curl, Java, Maven) are installed...")
        subprocess.run(['curl', '--version'], check=True)
        subprocess.run(['java', '-version'], check=True)
        subprocess.run(['mvn', '-v'], check=True)
        logging.info("All required tools are installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"A required tool is not installed: {str(e)}")
        raise SpringSetupError("A required tool (curl, Java, or Maven) is not installed.") from e

def _create_spring_project(project_name: str):
    """Creates the Spring Boot project structure."""
    try:
        logging.info(f"Creating Spring Boot project structure for: {project_name}")
        os.makedirs(project_name, exist_ok=True)
        subprocess.run(['curl', '-G', 'https://start.spring.io/starter.zip', '-d', 'type=maven-project', '-d', 'language=java', '-d', 'bootVersion=3.0.0', '-d', f'baseDir={project_name}', '-d', 'dependencies=web', '-o', f'{project_name}.zip'], check=True)
        import zipfile
        with zipfile.ZipFile(f'{project_name}.zip', 'r') as zf:
            zf.extractall('.')
        os.chdir(project_name)
        logging.info(f"Spring Boot project '{project_name}' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to create Spring Boot project '{project_name}': {str(e)}")
        raise SpringSetupError(f"Failed to create Spring Boot project '{project_name}'.") from e

def _render_spring_templates(details: dict):
    """Renders Spring-specific templates using the provided project details."""
    try:
        logging.info("Rendering Spring-specific templates...")
        render_template(
            env=_get_jinja_env(),
            template_name='backend/spring/application.properties.j2',
            context=details,
            output_path=f"{details['project_name']}/src/main/resources/application.properties"
        )
        logging.info("Spring-specific templates rendered successfully.")
    except Exception as e:
        logging.error(f"Failed to render Spring templates: {str(e)}")
        raise SpringSetupError(f"Failed to render Spring templates.") from e

def _create_docker_configuration(details: dict):
    """Creates Docker-related configuration files for the Spring Boot project."""
    try:
        logging.info("Creating Docker configuration for Spring Boot project...")

        dockerfile_content = f"""
# Use the official Maven image to build the project
FROM maven:3.8.5-openjdk-17 AS build
COPY src /home/app/src
COPY pom.xml /home/app
RUN mvn -f /home/app/pom.xml clean package

# Use a smaller base image to run the app
FROM openjdk:17-jdk-slim
COPY --from=build /home/app/target/{details['project_name']}.jar /usr/local/lib/{details['project_name']}.jar
EXPOSE 8080
ENTRYPOINT ["java","-jar","/usr/local/lib/{details['project_name']}.jar"]
"""

        with open(f"{details['project_name']}/Dockerfile", 'w') as dockerfile:
            dockerfile.write(dockerfile_content)
        logging.info("Dockerfile created successfully.")

        docker_compose_content = f"""
version: '3'
services:
  spring_app:
    build: .
    ports:
      - "8080:8080"
    volumes:
      - .:/home/app
"""

        with open(f"{details['project_name']}/docker-compose.yml", 'w') as docker_compose:
            docker_compose.write(docker_compose_content)
        logging.info("docker-compose.yml created successfully.")

    except Exception as e:
        logging.error(f"Failed to create Docker configuration: {str(e)}")
        raise SpringSetupError("Failed to create Docker configuration.") from e

def _get_jinja_env():
    """Returns a configured Jinja2 environment for rendering templates."""
    from jinja2 import Environment, FileSystemLoader
    template_dir = os.path.join(os.path.dirname(__file__), '../../../templates')
    return Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=True
    )

if __name__ == "__main__":
    # Example usage for testing the Spring Boot setup
    details = {
        'project_name': 'myspringapp',
        'environment': 'development',
        'database_url': 'jdbc:mysql://localhost:3306/mydatabase',
        'database_user': 'user',
        'database_password': 'password'
    }
    setup(details)
