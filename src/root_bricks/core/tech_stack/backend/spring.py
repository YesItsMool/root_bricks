import subprocess
import os
import logging

def is_tool_installed(tool_name):
    """Check if a tool is installed."""
    try:
        subprocess.run([tool_name, '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False

def setup():
    """Sets up a Spring Boot project."""
    try:
        if not is_tool_installed('curl'):
            raise EnvironmentError("cURL is not installed. Please install it to proceed.")
        
        subprocess.run(['curl', '-G', 'https://start.spring.io/starter.zip', '-d', 'type=maven-project', '-d', 'language=java', '-d', 'bootVersion=3.0.0', '-d', 'baseDir=my-spring-app', '-d', 'dependencies=web', '-o', 'my-spring-app.zip'], check=True)
        subprocess.run(['unzip', 'my-spring-app.zip'], check=True)
        os.chdir('my-spring-app')
        logging.info("Spring Boot project 'my-spring-app' created successfully.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up Spring Boot: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a Spring Boot project."""
    return """
# Use the official maven/Java image to build the app
FROM maven:3.8.5-openjdk-17 AS build
COPY src /home/app/src
COPY pom.xml /home/app
RUN mvn -f /home/app/pom.xml clean package

# Use a smaller base image for running the app
FROM openjdk:17-jdk-slim
COPY --from=build /home/app/target/my-spring-app.jar /usr/local/lib/my-spring-app.jar
EXPOSE 8080
ENTRYPOINT ["java","-jar","/usr/local/lib/my-spring-app.jar"]
"""
