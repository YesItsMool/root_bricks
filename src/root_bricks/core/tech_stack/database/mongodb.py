import subprocess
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
    """Sets up a MongoDB database."""
    try:
        if not is_tool_installed('mongod'):
            raise EnvironmentError("MongoDB is not installed. Please install it to proceed.")
        
        logging.info("MongoDB is already installed.")
    except subprocess.CalledProcessError as e:
        logging.error(f"Failed to set up MongoDB: {str(e)}")
        raise
    except EnvironmentError as e:
        logging.error(str(e))
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for MongoDB."""
    return """
# Install MongoDB
RUN apt-get update && apt-get install -y mongodb

# Set environment variables (if needed)
# ENV MONGO_INITDB_ROOT_USERNAME=myuser
# ENV MONGO_INITDB_ROOT_PASSWORD=mypassword

# Expose MongoDB port
EXPOSE 27017

# Run MongoDB
CMD ["mongod"]
"""
