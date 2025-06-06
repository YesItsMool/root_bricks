# src/root_bricks/utils/linking/angular_linking.py

import os
import json
import logging
from .utils import add_cors_settings, configure_proxy
from src.root_bricks.utils.file_ops import FileOpsError

def link_angular(backend: str, project_name: str):
    """Link Angular frontend with the specified backend."""
    if backend.lower() == "django":
        _link_angular_django(project_name)
    elif backend.lower() == "flask":
        _link_angular_flask(project_name)
    elif backend.lower() == "express":
        _link_angular_express(project_name)
    elif backend.lower() == "spring":
        _link_angular_spring(project_name)
    elif backend.lower() == "php":
        _link_angular_php(project_name)
    else:
        raise FileOpsError(f"Linking for Angular frontend with {backend} backend is not implemented.")

def _link_angular_django(project_name: str):
    django_settings_path = os.path.join(project_name, "backend", "settings.py")
    add_cors_settings(django_settings_path, "django")
    configure_proxy(project_name, "angular", "http://localhost:8000")

def _link_angular_flask(project_name: str):
    flask_app_path = os.path.join(project_name, "backend", "app.py")
    add_cors_settings(flask_app_path, "flask")
    configure_proxy(project_name, "angular", "http://localhost:5000")

def _link_angular_express(project_name: str):
    express_app_path = os.path.join(project_name, "backend", "app.js")
    add_cors_settings(express_app_path, "express")
    configure_proxy(project_name, "angular", "http://localhost:3000")

def _link_angular_spring(project_name: str):
    spring_application_properties_path = os.path.join(project_name, "backend", "src", "main", "resources", "application.properties")
    add_cors_settings(spring_application_properties_path, "spring")
    configure_proxy(project_name, "angular", "http://localhost:8080")

def _link_angular_php(project_name: str):
    php_ini_path = os.path.join(project_name, "backend", "php.ini")
    add_cors_settings(php_ini_path, "php")
    configure_proxy(project_name, "angular", "http://localhost:8000")
