import logging

def handle_error(exception: Exception):
    """
    Handle and log exceptions that occur during project creation.
    """
    logging.error(f"An error occurred: {str(exception)}")
    # You can add more sophisticated error handling here if needed
