import os
import logging

def setup():
    """Sets up a basic web project with HTML, CSS, and JavaScript."""
    try:
        os.makedirs('mywebapp', exist_ok=True)
        os.makedirs('mywebapp/css', exist_ok=True)
        os.makedirs('mywebapp/js', exist_ok=True)

        with open('mywebapp/index.html', 'w') as f:
            f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Web App</title>
    <link rel="stylesheet" href="css/styles.css">
</head>
<body>
    <h1>Hello, World!</h1>
    <script src="js/scripts.js"></script>
</body>
</html>
""")
        with open('mywebapp/css/styles.css', 'w') as f:
            f.write("""
body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    background-color: #f4f4f4;
}
h1 {
    color: #333;
}
""")
        with open('mywebapp/js/scripts.js', 'w') as f:
            f.write("""
document.addEventListener('DOMContentLoaded', function() {
    console.log('Hello, World!');
});
""")

        logging.info("Basic web project 'mywebapp' created successfully.")
    except Exception as e:
        logging.error(f"Failed to set up basic web project: {str(e)}")
        raise

def docker_configuration() -> str:
    """Returns Dockerfile configuration for a basic web project."""
    return """
# Use the official Nginx image for static web serving
FROM nginx:alpine
COPY ./mywebapp /usr/share/nginx/html
EXPOSE 80
"""
