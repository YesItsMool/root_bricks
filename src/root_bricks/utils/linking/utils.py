# src/root_bricks/utils/linking/utils.py

import os
import json

def add_cors_settings(file_path: str, backend_type: str):
    """Add CORS settings based on backend type."""
    with open(file_path, 'a') as file:
        if backend_type == "django":
            file.write("\n# CORS settings\n")
            file.write("CORS_ORIGIN_ALLOW_ALL = True\n")
            file.write("INSTALLED_APPS += ['corsheaders']\n")
            file.write("MIDDLEWARE += ['corsheaders.middleware.CorsMiddleware']\n")
        elif backend_type == "flask":
            file.write("\n# CORS settings for Flask\n")
            file.write("from flask_cors import CORS\n")
            file.write("CORS(app)\n")
        elif backend_type == "express":
            file.write("\n// CORS settings for Express\n")
            file.write("const cors = require('cors');\n")
            file.write("app.use(cors());\n")
        elif backend_type == "spring":
            file.write("\n# CORS settings for Spring Boot\n")
            file.write("spring.web.cors.allowed-origins=http://localhost:4200\n")
            file.write("spring.web.cors.allowed-methods=GET,POST,PUT,DELETE\n")
        elif backend_type == "php":
            file.write("\n; CORS settings for PHP\n")
            file.write("header('Access-Control-Allow-Origin: *');\n")
            file.write("header('Access-Control-Allow-Methods: GET, POST, OPTIONS');\n")

def configure_proxy(project_name: str, frontend_type: str, target_url: str):
    """Configure proxy for frontend to backend communication."""
    proxy_path = os.path.join(project_name, "frontend", "proxy.conf.json")
    proxy_config = {
        "/api": {
            "target": target_url,
            "secure": False
        }
    }
    with open(proxy_path, 'w') as proxy_file:
        json.dump(proxy_config, proxy_file, indent=2)
