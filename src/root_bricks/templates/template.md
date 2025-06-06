ok first fix this as expert 
# src/root_bricks/utils/template_renderer.py

import os
import logging
from jinja2 import Environment, FileSystemLoader, select_autoescape

logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("template_renderer.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

class TemplateRenderingError(Exception):
    """Custom exception for template rendering errors."""
    pass

def render_project_templates(details: dict):
    """
    Renders project templates based on the selected technologies.
    
    Args:
        details (dict): Project details including frontend, backend, database, and other configuration options.
    
    Raises:
        TemplateRenderingError: If template rendering fails.
    """
    logging.info("Starting template rendering...")
    
    try:
        # Define the template directory path
        template_dir = os.path.join(os.path.dirname(__file__), '../../templates')
        
        # Initialize the Jinja2 environment
        env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml', 'j2'])
        )
        
        # Render common files
        render_template(env, 'common/README.md.j2', details, 'README.md')
        render_template(env, 'common/.gitignore.j2', details, '.gitignore')
        
        # Render frontend templates
        if details['frontend'] != 'None':
            render_frontend_templates(env, details)
        
        # Render backend templates
        if details['backend'] != 'None':
            render_backend_templates(env, details)
        
        # Render database templates
        if details['database'] != 'None':
            render_database_templates(env, details)
        
        logging.info("Template rendering completed successfully.")
    except Exception as e:
        logging.error(f"Error during template rendering: {str(e)}")
        raise TemplateRenderingError(f"Template rendering failed: {str(e)}") from e

def render_template(env: Environment, template_name: str, context: dict, output_path: str):
    """
    Renders a single template file with the given context.
    
    Args:
        env (Environment): The Jinja2 environment.
        template_name (str): The name of the template file.
        context (dict): The context to render the template with.
        output_path (str): The output file path.
    
    Raises:
        TemplateRenderingError: If the template cannot be rendered.
    """
    try:
        template = env.get_template(template_name)
        rendered_content = template.render(context)
        
        # Ensure the output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # Write the rendered content to the output file
        with open(output_path, 'w') as f:
            f.write(rendered_content)
        logging.info(f"Rendered template '{template_name}' to '{output_path}'")
    except Exception as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise TemplateRenderingError(f"Failed to render template '{template_name}'.") from e

def render_frontend_templates(env: Environment, details: dict):
    """Renders frontend-specific templates."""
    try:
        frontend = details['frontend'].lower()
        
        if frontend == 'react':
            render_template(env, 'frontend/react/config.js.j2', details, 'frontend/config.js')
            render_template(env, 'frontend/react/index.html.j2', details, 'frontend/index.html')
        elif frontend == 'angular':
            render_template(env, 'frontend/angular/angular.json.j2', details, 'frontend/angular.json')
            render_template(env, 'frontend/angular/main.ts.j2', details, 'frontend/src/main.ts')
            render_template(env, 'frontend/angular/index.html.j2', details, 'frontend/src/index.html')
            render_template(env, 'frontend/angular/styles.css.j2', details, 'frontend/src/styles.css')
        elif frontend == 'vue':
            render_template(env, 'frontend/vue/vue.config.js.j2', details, 'frontend/vue.config.js')
            render_template(env, 'frontend/vue/main.js.j2', details, 'frontend/src/main.js')
            render_template(env, 'frontend/vue/App.vue.j2', details, 'frontend/src/App.vue')
            render_template(env, 'frontend/vue/index.html.j2', details, 'frontend/public/index.html')
        else:
            logging.warning(f"Unknown frontend: {details['frontend']}")
            raise TemplateRenderingError(f"Unknown frontend: {details['frontend']}")
    except Exception as e:
        logging.error(f"Failed to render frontend templates for {details['frontend']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render frontend templates for {details['frontend']}.") from e

def render_backend_templates(env: Environment, details: dict):
    """Renders backend-specific templates."""
    try:
        backend = details['backend'].lower()
        
        if backend == 'django':
            render_template(env, 'backend/django/settings.py.j2', details, 'backend/settings.py')
            render_template(env, 'backend/django/urls.py.j2', details, 'backend/urls.py')
        elif backend == 'flask':
            render_template(env, 'backend/flask/app.py.j2', details, 'backend/app.py')
            render_template(env, 'backend/flask/config.py.j2', details, 'backend/config.py')
            render_template(env, 'backend/flask/requirements.txt.j2', details, 'backend/requirements.txt')
            render_template(env, 'backend/flask/run.py.j2', details, 'backend/run.py')
        elif backend == 'express':
            render_template(env, 'backend/express/app.js.j2', details, 'backend/app.js')
            render_template(env, 'backend/express/config.js.j2', details, 'backend/config.js')
            render_template(env, 'backend/express/routes.js.j2', details, 'backend/routes.js')
            render_template(env, 'backend/express/package.json.j2', details, 'backend/package.json')
        else:
            logging.warning(f"Unknown backend: {details['backend']}")
            raise TemplateRenderingError(f"Unknown backend: {details['backend']}")
    except Exception as e:
        logging.error(f"Failed to render backend templates for {details['backend']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render backend templates for {details['backend']}.") from e

def render_database_templates(env: Environment, details: dict):
    """Renders database-specific templates."""
    try:
        database = details['database'].lower()
        
        if database == 'postgresql':
            render_template(env, 'database/postgresql/config.py.j2', details, 'backend/database_config.py')
        elif database == 'mysql':
            render_template(env, 'database/mysql/config.py.j2', details, 'backend/database_config.py')
        elif database == 'sqlite':
            render_template(env, 'database/sqlite/config.py.j2', details, 'backend/database_config.py')
        elif database == 'mongodb':
            render_template(env, 'database/mongodb/config.py.j2', details, 'backend/database_config.py')
            render_template(env, 'database/mongodb/connection.js.j2', details, 'backend/connection.js')
        else:
            logging.warning(f"Unknown database: {details['database']}")
            raise TemplateRenderingError(f"Unknown database: {details['database']}")
    except Exception as e:
        logging.error(f"Failed to render database templates for {details['database']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render database templates for {details['database']}.") from e

if __name__ == "__main__":
    # Example usage
    details = {
        'project_name': 'MyProject',
        'project_description': 'A sample project',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'secret_key': 'supersecretkey',
        'debug': True,
        'allowed_hosts': ['localhost', '127.0.0.1'],
        'database_engine': 'postgresql',
        'database_name': 'mydatabase',
        'database_user': 'user',
        'database_password': 'password',
        'database_host': 'localhost',
        'database_port': '5432',
        'api_url': 'http://localhost:8000',
        'repository_url': 'https://github.com/myusername/myproject',
        'license': 'MIT',
        'author': 'Your Name'
    }
    render_project_templates(details)


# templates/backend/django/settings.py.j2

import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = '{{ secret_key }}'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = {{ debug }}

ALLOWED_HOSTS = {{ allowed_hosts | tojson }}

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third-party apps
    {% if third_party_apps %}
    {% for app in third_party_apps %}
    '{{ app }}',
    {% endfor %}
    {% endif %}
    # Your apps here
    {% if custom_apps %}
    {% for app in custom_apps %}
    '{{ app }}',
    {% endfor %}
    {% endif %}
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = '{{ project_name }}.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = '{{ project_name }}.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.{{ database_engine }}',
        'NAME': '{{ database_name }}',
        {% if database_user %}
        'USER': '{{ database_user }}',
        'PASSWORD': '{{ database_password }}',
        {% endif %}
        'HOST': '{{ database_host }}',
        'PORT': '{{ database_port }}',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = '{{ language_code }}'

TIME_ZONE = '{{ time_zone }}'

USE_I18N = True

USE_L10N = True

USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'static')

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# templates/backend/django/urls.py.j2

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    {% for app in apps %}
    path('{{ app }}/', include('{{ app }}.urls')),
    {% endfor %}
]

# Add any additional URL patterns below

// templates/backend/express/app.js.j2

const express = require('express');
const app = express();
const path = require('path');
const logger = require('morgan');

// Middleware
app.use(logger('dev'));
app.use(express.json());
app.use(express.urlencoded({ extended: false }));

// Static files
app.use(express.static(path.join(__dirname, 'public')));

// Routes
{% if additional_routes %}
{% for route in additional_routes %}
const {{ route }} = require('./routes/{{ route }}');
app.use('/{{ route }}', {{ route }});
{% endfor %}
{% endif %}

// Catch 404 and forward to error handler
app.use((req, res, next) => {
  const err = new Error('Not Found');
  err.status = 404;
  next(err);
});

// Error handler
app.use((err, req, res, next) => {
  res.status(err.status || 500);
  res.json({
    message: err.message,
    error: process.env.NODE_ENV === 'development' ? err : {}
  });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});

// templates/backend/express/config.js.j2

module.exports = {
    secretKey: '{{ secret_key }}',
    dbUrl: '{{ database_url }}',
    port: process.env.PORT || 3000,
    environment: process.env.NODE_ENV || 'development'
};

// templates/backend/express/package.json.j2

{
  "name": "{{ project_name }}",
  "version": "1.0.0",
  "description": "{{ project_description }}",
  "main": "app.js",
  "scripts": {
    "start": "node app.js",
    "dev": "nodemon app.js"
  },
  "dependencies": {
    "express": "^4.17.1",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^2.0.15"
  },
  "author": "{{ author }}",
  "license": "MIT"
}

// templates/backend/express/routes.js.j2

const express = require('express');
const router = express.Router();

router.get('/', (req, res) => {
    res.status(200).json({ message: 'API is working' });
});

module.exports = router;

# templates/backend/flask/app.py.j2

from flask import Flask
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

{% if blueprints %}
{% for blueprint in blueprints %}
from {{ blueprint }} import bp as {{ blueprint }}_bp
app.register_blueprint({{ blueprint }}_bp)
{% endfor %}
{% endif %}

@app.route('/')
def index():
    return "Hello, World!"

if __name__ == "__main__":
    app.run(debug={{ debug }})

# templates/backend/flask/config.py.j2

import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or '{{ secret_key }}'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or '{{ database_url }}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = {{ debug }}
    ENV = os.environ.get('FLASK_ENV') or '{{ environment }}'
    TESTING = {{ testing }}

# templates/backend/flask/requirements.txt.j2

Flask==2.1.0
Flask-SQLAlchemy==2.5.1
python-dotenv==0.19.0
{% if use_migrate %}
Flask-Migrate==3.1.0
{% endif %}
{% if use_jwt %}
Flask-JWT-Extended==4.3.1
{% endif %}

# templates/backend/flask/run.py.j2

from app import app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

# templates/backend/php/composer.json.j2

{
    "name": "{{ project_name }}",
    "description": "{{ project_description }}",
    "require": {
        "slim/slim": "^4.8",
        "slim/psr7": "^1.4",
        "monolog/monolog": "^2.3"
    },
    "autoload": {
        "psr-4": {
            "App\\": "src/"
        }
    },
    "scripts": {
        "start": "php -S localhost:8080 -t public"
    },
    "authors": [
        {
            "name": "{{ author }}",
            "email": "{{ email }}"
        }
    ],
    "license": "MIT"
}

# templates/backend/php/config.php.j2

<?php

return [
    'settings' => [
        'displayErrorDetails' => {{ display_error_details }},
        'logErrorDetails' => {{ log_error_details }},
        'logErrors' => {{ log_errors }},
        'db' => [
            'driver' => 'mysql',
            'host' => '{{ db_host }}',
            'database' => '{{ db_name }}',
            'username' => '{{ db_user }}',
            'password' => '{{ db_password }}',
            'charset' => 'utf8',
            'collation' => 'utf8_unicode_ci',
            'prefix' => '',
        ],
    ],
];

# templates/backend/php/index.php.j2

<?php

require 'vendor/autoload.php';

use Slim\Factory\AppFactory;

$app = AppFactory::create();

{% if routes %}
{% for route in routes %}
require __DIR__ . '/routes/{{ route }}.php';
{% endfor %}
{% endif %}

$app->run();

# templates/backend/php/routes.php.j2

<?php

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Slim\Routing\RouteCollectorProxy;

{% if routes %}
{% for route in routes %}
$app->group('/{{ route }}', function (RouteCollectorProxy $group) {
    $group->get('', function (Request $request, Response $response) {
        $response->getBody()->write("{{ route }} GET route");
        return $response;
    });
    $group->post('', function (Request $request, Response $response) {
        $response->getBody()->write("{{ route }} POST route");
        return $response;
    });
});
{% endfor %}
{% endif %}

# templates/backend/spring/application.properties.j2

# Server Configuration
server.port={{ server_port }}

# Database Configuration
spring.datasource.url=jdbc:postgresql://{{ db_host }}:{{ db_port }}/{{ db_name }}
spring.datasource.username={{ db_user }}
spring.datasource.password={{ db_password }}
spring.datasource.driver-class-name=org.postgresql.Driver
spring.jpa.database-platform=org.hibernate.dialect.PostgreSQLDialect

# Hibernate Configuration
spring.jpa.hibernate.ddl-auto=update
spring.jpa.show-sql=true

# Thymeleaf Configuration
spring.thymeleaf.cache=false

# Security Configuration
spring.security.user.name={{ security_user }}
spring.security.user.password={{ security_password }}

# templates/backend/spring/Controller.java.j2

package {{ package_name }}.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class {{ controller_name }} {

    @GetMapping("/hello")
    public String sayHello() {
        return "Hello, World!";
    }
}

# templates/backend/spring/MainApplication.java.j2

package {{ package_name }};

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class {{ class_name }} {

    public static void main(String[] args) {
        SpringApplication.run({{ class_name }}.class, args);
    }

}

# templates/backend/spring/pom.xml.j2

<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>{{ group_id }}</groupId>
    <artifactId>{{ artifact_id }}</artifactId>
    <version>{{ version }}</version>
    <packaging>jar</packaging>

    <name>{{ project_name }}</name>
    <description>{{ project_description }}</description>

    <properties>
        <java.version>11</java.version>
    </properties>

    <dependencies>
        <!-- Spring Boot Starter Dependencies -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-data-jpa</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-security</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-thymeleaf</artifactId>
        </dependency>

        <!-- Database Dependency -->
        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <scope>runtime</scope>
        </dependency>

        <!-- Testing Dependencies -->
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>

# Environment Configuration

# Secret Key
SECRET_KEY={{ secret_key }}

# Debug Mode
DEBUG={{ debug }}

# Allowed Hosts
ALLOWED_HOSTS={{ allowed_hosts | join(",") }}

# Database Configuration
DATABASE_URL={{ database_url }}

# API Base URL (Frontend)
API_BASE_URL={{ api_base_url }}

# Additional Environment Variables
{% if additional_env_vars %}
{% for key, value in additional_env_vars.items() %}
{{ key }}={{ value }}
{% endfor %}
{% endif %}

# General
*.log
*.tmp
*.cache
*.bak
*.swp
.DS_Store
*.env
*.key
*.pem
*.crt
logs/
*.log

# Python
__pycache__/
*.py[cod]
*.pyo
*.pyd
.Python
{% if backend == "Django" or backend == "Flask" %}
venv/
env/
{% endif %}

{% if backend == "Django" %}
# Django
*.sqlite3
*.pyc
db.sqlite3
/media/
{% endif %}

{% if backend == "Flask" %}
# Flask
instance/
.webassets-cache
*.pyc
*.pyo
*.pyd
{% endif %}

{% if frontend == "React" or frontend == "Angular" or frontend == "Vue" %}
# Node.js
node_modules/
npm-debug.log
yarn-error.log
{% endif %}

{% if frontend == "React" %}
# React
build/
dist/
{% endif %}

{% if frontend == "Angular" %}
# Angular
dist/
.idea/
.vscode/
*.sublime-project
*.sublime-workspace
{% endif %}

{% if frontend == "Vue" %}
# Vue
dist/
*.env.local
*.env.*.local
{% endif %}

# IDEs and Editors
.idea/
.vscode/
*.sublime-project
*.sublime-workspace

# OS-specific
# MacOS
.DS_Store
.AppleDouble
.LSOverride

# Windows
Thumbs.db
ehthumbs.db
Desktop.ini
$RECYCLE.BIN/

# Linux
*~

# Docker
docker-compose.override.yml
.env

# Secrets
*.env
*.key
*.pem
*.crt

# Logs
logs/
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

version: '3.8'

services:
  db:
    image: postgres:13
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      - POSTGRES_DB={{ database_name }}
      - POSTGRES_USER={{ database_user }}
      - POSTGRES_PASSWORD={{ database_password }}
    ports:
      - "5432:5432"

  backend:
    build: .
    command: gunicorn --bind 0.0.0.0:8000 {{ project_name }}.wsgi:application
    volumes:
      - .:/code
    ports:
      - "8000:8000"
    depends_on:
      - db
    env_file:
      - .env

  frontend:
    build:
      context: ./frontend
    volumes:
      - ./frontend:/app
    ports:
      - "3000:3000"
    command: npm start
    environment:
      - API_URL=http://localhost:8000/api
      - NODE_ENV=development

volumes:
  postgres_data:

# Dockerfile for {{ project_name }}

# Backend ({{ backend }})
{% if backend in ['Django', 'Flask'] %}
FROM python:3.9-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set work directory
WORKDIR /code

# Install dependencies
COPY requirements.txt /code/
RUN pip install -r requirements.txt

# Copy project
COPY . /code/

# Run application
CMD gunicorn --bind :8000 {{ project_name }}.wsgi:application
{% endif %}

# Frontend ({{ frontend }})
{% if frontend in ['React', 'Angular', 'Vue'] %}
FROM node:14-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
{% endif %}

MIT License

Copyright (c) {{ current_year }} {{ author }}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

# Makefile for {{ project_name }}

install:
	pip install -r requirements.txt
	npm install --prefix frontend

migrate:
	python manage.py migrate

runserver:
	python manage.py runserver

test:
	pytest

build-frontend:
	npm run build --prefix frontend

docker-build:
	docker-compose build

docker-up:
	docker-compose up

docker-down:
	docker-compose down

clean:
	find . -name "*.pyc" -exec rm -f {} \;
	find . -name "*.pyo" -exec rm -f {} \;
	find . -name "*~" -exec rm -f {} \;

# {{ project_name }}

{{ project_description }}

## Table of Contents

- [Project Overview](#project-overview)
- [Tech Stack](#tech-stack)
- [Setup Instructions](#setup-instructions)
- [Usage](#usage)
- [Contributing](#contributing)
- [License](#license)

## Project Overview

{{ project_name }} is a {{ project_type }} application built using the following technologies:

- **Frontend**: {{ frontend }}
- **Backend**: {{ backend }}
- **Database**: {{ database }}

## Tech Stack

- **Frontend**: {{ frontend }}
  - Description: {{ frontend_description }}
- **Backend**: {{ backend }}
  - Description: {{ backend_description }}
- **Database**: {{ database }}
  - Description: {{ database_description }}

## Setup Instructions

### Prerequisites

Make sure you have the following installed:

- {{ prerequisites }}

### Installation

1. Clone the repository:
    ```bash
    git clone {{ repository_url }}
    ```
2. Navigate to the project directory:
    ```bash
    cd {{ project_name }}
    ```
3. Follow the specific setup instructions based on your selected stack:

    {% if frontend != 'None' %}
    ### Frontend Setup ({{ frontend }})

    ```bash
    cd frontend
    {{ frontend_setup_command }}
    ```

    {% endif %}

    ### Backend Setup ({{ backend }})

    ```bash
    cd backend
    {{ backend_setup_command }}
    ```

    {% if database != 'None' %}
    ### Database Setup ({{ database }})

    ```bash
    {{ database_setup_command }}
    ```

    {% endif %}

### Usage

To start the application, use the following commands:

{% if frontend != 'None' %}
- **Frontend**:
    ```bash
    cd frontend
    {{ frontend_run_command }}
    ```

{% endif %}

- **Backend**:
    ```bash
    cd backend
    {{ backend_run_command }}
    ```

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a new branch (`git checkout -b feature-branch`).
3. Make your changes and commit them (`git commit -m 'Add some feature'`).
4. Push to the branch (`git push origin feature-branch`).
5. Create a new Pull Request.

## License

This project is licensed under the {{ license }} License - see the [LICENSE](LICENSE) file for details.

import com.mongodb.MongoClient;
import com.mongodb.MongoClientURI;
import com.mongodb.client.MongoDatabase;

public class MongoConfig {
    private static final String URI = "{{ mongo_uri }}";
    private static MongoClient mongoClient = new MongoClient(new MongoClientURI(URI));
    private static MongoDatabase database = mongoClient.getDatabase("mydatabase");

    public static MongoDatabase getDatabase() {
        return database;
    }
}

// MongoDB Configuration

const mongoose = require('mongoose');

const mongoURI = '{{ mongo_uri }}';

mongoose.connect(mongoURI, {
  useNewUrlParser: true,
  useUnifiedTopology: true,
})
  .then(() => console.log('MongoDB connected...'))
  .catch(err => console.error('MongoDB connection error:', err));

module.exports = mongoose;

from pymongo import MongoClient

client = MongoClient('{{ mongo_uri }}')
db = client.get_database()

import com.mongodb.client.MongoCollection;
import com.mongodb.client.MongoDatabase;
import org.bson.Document;

public class MongoDBInit {
    public static void main(String[] args) {
        MongoDatabase database = MongoConfig.getDatabase();
        
        // Define a sample collection
        MongoCollection<Document> collection = database.getCollection("SampleCollection");
        
        // Insert a default document
        Document defaultDocument = new Document("name", "Default Document")
                .append("createdAt", new java.util.Date());
        collection.insertOne(defaultDocument);

        System.out.println("Default document inserted into MongoDB.");
    }
}

// MongoDB Initialization Script

const mongoose = require('mongoose');
const config = require('./mongo-config');

// Define a sample schema
const SampleSchema = new mongoose.Schema({
  name: {
    type: String,
    required: true
  },
  createdAt: {
    type: Date,
    default: Date.now
  }
});

// Create a model
const Sample = mongoose.model('Sample', SampleSchema);

// Insert a default document
const initialize = async () => {
  try {
    const defaultDocument = new Sample({ name: 'Default Document' });
    await defaultDocument.save();
    console.log('Default document inserted into MongoDB.');
  } catch (err) {
    console.error('Error initializing MongoDB:', err);
  } finally {
    mongoose.connection.close();
  }
};

initialize();

from pymongo import MongoClient

client = MongoClient('{{ mongo_uri }}')
db = client.get_database()

# Define a sample collection
collection = db['SampleCollection']

# Insert a default document
default_document = {"name": "Default Document", "createdAt": db.command("serverStatus")["localTime"]}
collection.insert_one(default_document)

print("Default document inserted into MongoDB.")
client.close()

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

public class MySQLConfig {
    private static final String URL = "jdbc:mysql://{{ mysql_host }}/{{ mysql_database }}";
    private static final String USER = "{{ mysql_user }}";
    private static final String PASSWORD = "{{ mysql_password }}";

    public static Connection connect() throws SQLException {
        return DriverManager.getConnection(URL, USER, PASSWORD);
    }
}

// MySQL Configuration

const mysql = require('mysql2/promise');

const connection = mysql.createPool({
  host: '{{ mysql_host }}',
  user: '{{ mysql_user }}',
  password: '{{ mysql_password }}',
  database: '{{ mysql_database }}',
  waitForConnections: true,
  connectionLimit: 10,
  queueLimit: 0
});

connection.getConnection()
  .then(() => console.log('MySQL connected...'))
  .catch(err => console.error('MySQL connection error:', err));

module.exports = connection;

import mysql.connector

connection = mysql.connector.connect(
    host='{{ mysql_host }}',
    user='{{ mysql_user }}',
    password='{{ mysql_password }}',
    database='{{ mysql_database }}'
)

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;

public class MySQLInit {
    public static void main(String[] args) {
        try (Connection connection = MySQLConfig.connect();
             Statement statement = connection.createStatement()) {

            // Create a sample table if it doesn't exist
            statement.executeUpdate("""
                CREATE TABLE IF NOT EXISTS SampleTable (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """);

            // Insert a default row
            statement.executeUpdate("INSERT INTO SampleTable (name) VALUES ('Default Entry')");

            System.out.println("Sample table and default entry initialized in MySQL.");

        } catch (SQLException e) {
            e.printStackTrace();
        }
    }
}

// MySQL Initialization Script

const connection = require('./mysql-config');

const initialize = async () => {
  try {
    // Create a sample table if it doesn't exist
    await connection.query(`
      CREATE TABLE IF NOT EXISTS SampleTable (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      )
    `);

    // Insert a default row
    await connection.query('INSERT INTO SampleTable (name) VALUES (?)', ['Default Entry']);

    console.log('Sample table and default entry initialized in MySQL.');

  } catch (err) {
    console.error('Error initializing MySQL:', err);
  } finally {
    await connection.end();
  }
};

initialize();

import mysql.connector

connection = mysql.connector.connect(
    host='{{ mysql_host }}',
    user='{{ mysql_user }}',
    password='{{ mysql_password }}',
    database='{{ mysql_database }}'
)

cursor = connection.cursor()

# Create a sample table if it doesn't exist
cursor.execute('''
    CREATE TABLE IF NOT EXISTS SampleTable (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

# Insert a default row
cursor.execute("INSERT INTO SampleTable (name) VALUES ('Default Entry')")

connection.commit()
cursor.close()
connection.close()

print("Sample table and default entry initialized in MySQL.")

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

public class PostgresConfig {
    private static final String URL = "jdbc:postgresql://{{ postgres_host }}/{{ postgres_database }}";
    private static final String USER = "{{ postgres_user }}";
    private static final String PASSWORD = "{{ postgres_password }}";

    public static Connection connect() throws SQLException {
        return DriverManager.getConnection(URL, USER, PASSWORD);
    }
}
// PostgreSQL Configuration

const { Pool } = require('pg');

const pool = new Pool({
  host: '{{ postgres_host }}',
  user: '{{ postgres_user }}',
  password: '{{ postgres_password }}',
  database: '{{ postgres_database }}',
  port: {{ postgres_port }},
  max: 10, // max number of clients in the pool
  idleTimeoutMillis: 30000, // close idle clients after 30 seconds
});

module.exports = pool;

import psycopg2

connection = psycopg2.connect(
    host='{{ postgres_host }}',
    user='{{ postgres_user }}',
    password='{{ postgres_password }}',
    database='{{ postgres_database }}'
)

CREATE TABLE IF NOT EXISTS SampleTable (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO SampleTable (name) VALUES ('Default Entry');

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;

public class PostgresSeed {
    public static void main(String[] args) {
        try (Connection connection = PostgresConfig.connect()) {

            String sql = """
                INSERT INTO SampleTable (name)
                VALUES 
                ('Sample Data 1'),
                ('Sample Data 2'),
                ('Sample Data 3')
            """;

            try (PreparedStatement pstmt = connection.prepareStatement(sql)) {
                pstmt.executeUpdate();
                System.out.println("Database seeding completed successfully.");
            }

        } catch (SQLException e) {
            e.printStackTrace();
        }
    }
}

// PostgreSQL Seeding Script

const pool = require('./postgres-config');

const seedDatabase = async () => {
  try {
    const client = await pool.connect();

    await client.query(`
      INSERT INTO SampleTable (name)
      VALUES 
      ('Sample Data 1'),
      ('Sample Data 2'),
      ('Sample Data 3');
    `);

    console.log('Database seeding completed successfully.');
  } catch (err) {
    console.error('Error seeding database:', err);
  } finally {
    pool.end();
  }
};

seedDatabase();

import psycopg2

connection = psycopg2.connect(
    host='{{ postgres_host }}',
    user='{{ postgres_user }}',
    password='{{ postgres_password }}',
    database='{{ postgres_database }}'
)

cursor = connection.cursor()

# Insert sample data
cursor.execute('''
    INSERT INTO SampleTable (name)
    VALUES 
    ('Sample Data 1'),
    ('Sample Data 2'),
    ('Sample Data 3')
''')

connection.commit()
cursor.close()
connection.close()

print("Database seeding completed successfully.")

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

public class SQLiteConfig {
    private static final String URL = "jdbc:sqlite:{{ sqlite_database }}";

    public static Connection connect() throws SQLException {
        return DriverManager.getConnection(URL);
    }
}

// SQLite Configuration

const sqlite3 = require('sqlite3').verbose();
const path = require('path');

const dbPath = path.resolve(__dirname, '{{ sqlite_database }}');

const db = new sqlite3.Database(dbPath, (err) => {
  if (err) {
    console.error('Could not open database', err);
  } else {
    console.log('Connected to the SQLite database');
  }
});

module.exports = db;

import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), '{{ sqlite_database }}')
connection = sqlite3.connect(db_path)

CREATE TABLE IF NOT EXISTS SampleTable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    createdAt TEXT DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO SampleTable (name) VALUES ('Default Entry');

// SQLite Seeding Script

const db = require('./sqlite-config');

const seedDatabase = () => {
  db.serialize(() => {
    db.run(`
      INSERT INTO SampleTable (name)
      VALUES 
      ('Sample Data 1'),
      ('Sample Data 2'),
      ('Sample Data 3');
    `, (err) => {
      if (err) {
        return console.error('Error seeding database:', err.message);
      }
      console.log('Database seeding completed successfully.');
    });
  });

  db.close((err) => {
    if (err) {
      console.error('Error closing the database connection:', err.message);
    }
  });
};

seedDatabase();

{
  "$schema": "./node_modules/@angular/cli/lib/config/schema.json",
  "projects": {
    "{{ project_name }}": {
      "projectType": "application",
      "schematics": {},
      "root": "",
      "sourceRoot": "src",
      "prefix": "app",
      "architect": {
        "build": {
          "builder": "@angular-devkit/build-angular:browser",
          "options": {
            "outputPath": "dist/{{ project_name }}",
            "index": "src/index.html",
            "main": "src/main.ts",
            "polyfills": "src/polyfills.ts",
            "tsConfig": "tsconfig.app.json",
            "assets": ["src/favicon.ico", "src/assets"],
            "styles": ["src/styles.css"],
            "scripts": []
          }
        }
      }
    }
  }
}

/* You can add global styles to this file, and also import other style files */
h1 {
  color: #2c3e50;
}

<div style="text-align:center">
  <h1>
    Welcome to {{ project_name }}!
  </h1>
  <button (click)="sayHello()">Say Hello</button>
</div>

import { Component } from '@angular/core';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent {
  title = '{{ project_name }}';

  constructor() {}

  // Example method
  sayHello() {
    console.log("Hello, World!");
  }
}

import { BrowserModule } from '@angular/platform-browser';
import { NgModule } from '@angular/core';
import { AppComponent } from './app.component';
import { HttpClientModule } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

@NgModule({
  declarations: [
    AppComponent,
    {% for component in additional_components %}
    {{ component }},
    {% endfor %}
  ],
  imports: [
    BrowserModule,
    HttpClientModule,
    FormsModule,
    {% for module in additional_modules %}
    {{ module }},
    {% endfor %}
  ],
  providers: [],
  bootstrap: [AppComponent]
})
export class AppModule { }

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ project_name }}</title>
  <base href="/">
</head>
<body>
  <app-root></app-root>
</body>
</html>

import { platformBrowserDynamic } from '@angular/platform-browser-dynamic';
import { AppModule } from './app/app.module';

platformBrowserDynamic().bootstrapModule(AppModule)
  .catch(err => console.error(err));

{
  "name": "{{ project_name }}",
  "version": "0.0.1",
  "scripts": {
    "ng": "ng",
    "start": "ng serve",
    "build": "ng build",
    "test": "ng test",
    "lint": "ng lint",
    "e2e": "ng e2e"
  },
  "private": true,
  "dependencies": {
    "@angular/animations": "~12.2.0",
    "@angular/common": "~12.2.0",
    "@angular/compiler": "~12.2.0",
    "@angular/core": "~12.2.0",
    "@angular/forms": "~12.2.0",
    "@angular/platform-browser": "~12.2.0",
    "@angular/platform-browser-dynamic": "~12.2.0",
    "@angular/router": "~12.2.0",
    "rxjs": "~6.6.0",
    "tslib": "^2.3.0",
    "zone.js": "~0.11.4"
  },
  "devDependencies": {
    "@angular-devkit/build-angular": "~12.2.0",
    "@angular/cli": "~12.2.0",
    "@angular/compiler-cli": "~12.2.0",
    "@types/node": "^12.20.21",
    "typescript": "~4.3.5"
  }
}

/* You can add global styles to this file, and also import other style files */
body {
    font-family: Arial, sans-serif;
}

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ project_name }}</title>
    <link rel="stylesheet" href="{{ static_url('css/main.css') }}">
    <script src="{{ static_url('js/main.js') }}" defer></script>
</head>
<body>
    <div id="app">
        {% block content %}
        <!-- Content goes here -->
        {% endblock %}
    </div>

    {% block scripts %}
    <script>
        // Generic error handling
        window.onerror = function(message, source, lineno, colno, error) {
            console.error("Error: " + message + " at " + source + ":" + lineno + ":" + colno);
            return true; // Prevents the firing of the default event handler
        };
    </script>
    {% endblock %}
</body>
</html>

body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 0;
    background-color: #f4f4f4;
}

#app {
    padding: 20px;
}

console.log("App started successfully.");

// Example of error handling
try {
    // Your code here
    console.log("Running the main logic.");
} catch (error) {
    console.error("An error occurred: ", error);
    // Optionally, report the error to a backend logging service
}

// Event listener for any unhandled promise rejections
window.addEventListener('unhandledrejection', function(event) {
    console.error("Unhandled rejection: ", event.reason);
    // Optionally, report the error to a backend logging service
});

// templates/frontend/react/App.js.j2

import React, { useEffect } from 'react';
import axios from 'axios';
import config from './config';

function App() {
    useEffect(() => {
        const fetchData = async () => {
            try {
                const response = await axios.get(`${config.apiUrl}/data`);
                console.log('Data fetched successfully:', response.data);
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        };

        fetchData();
    }, []);

    return (
        <div className="App">
            <header className="App-header">
                <h1>Welcome to {{ project_name }}</h1>
                <p>{{ project_description }}</p>
            </header>
        </div>
    );
}

export default App;

// templates/frontend/react/App.test.js.j2

import { render, screen } from '@testing-library/react';
import App from './App';

test('renders welcome message', () => {
    render(<App />);
    const linkElement = screen.getByText(/Welcome to {{ project_name }}/i);
    expect(linkElement).toBeInTheDocument();
});

// templates/frontend/react/config.js.j2

const config = {
    secretKey: '{{ secret_key }}',
    apiUrl: '{{ api_url }}'
};

module.exports = config;

<!-- templates/frontend/react/index.html.j2 -->

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ project_name }}</title>
</head>
<body>
    <div id="root"></div>
    <script src="./bundle.js"></script>
</body>
</html>

// templates/frontend/react/index.js.j2

import React from 'react';
import ReactDOM from 'react-dom';
import App from './App';

console.log('Starting React application...');

ReactDOM.render(
    <React.StrictMode>
        <App />
    </React.StrictMode>,
    document.getElementById('root')
);

console.log('React application started successfully.');

// templates/frontend/react/package.json.j2

{
  "name": "{{ project_name }}",
  "version": "1.0.0",
  "description": "{{ project_description }}",
  "main": "index.js",
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "dependencies": {
    "react": "^17.0.2",
    "react-dom": "^17.0.2",
    "react-scripts": "4.0.3",
    "axios": "^0.21.1"
  },
  "author": "{{ author }}",
  "license": "MIT"
}

// Configuration for {{ frontend }} frontend

export const config = {
  apiBaseUrl: '{{ api_base_url }}',
  {% if frontend == 'React' %}
  reactStrictMode: {{ react_strict_mode | lower }},
  {% elif frontend == 'Angular' %}
  enableProdMode: {{ enable_prod_mode | lower }},
  {% elif frontend == 'Vue' %}
  devtools: {{ devtools | lower }},
  {% endif %}
  logLevel: '{{ log_level | default('info') }}'  // Logging level configuration
};

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ project_name }} - {{ frontend }} Application</title>
  {% if frontend == 'React' %}
  <link rel="stylesheet" href="styles.css">  <!-- Additional stylesheet for React -->
  {% elif frontend == 'Angular' %}
  <link rel="stylesheet" href="styles.css">  <!-- Additional stylesheet for Angular -->
  {% elif frontend == 'Vue' %}
  <link rel="stylesheet" href="styles.css">  <!-- Additional stylesheet for Vue -->
  {% endif %}
</head>
<body>
  <div id="app"></div>
  {% if frontend == 'React' %}
  <script src="bundle.js"></script>
  {% elif frontend == 'Angular' %}
  <script src="main.js"></script>
  {% elif frontend == 'Vue' %}
  <script src="app.js"></script>
  {% endif %}
  <script>
    // Generic error handling
    window.onerror = function(message, source, lineno, colno, error) {
        console.error("Error: " + message + " at " + source + ":" + lineno + ":" + colno);
        return true; // Prevents the firing of the default event handler
    };
  </script>
</body>
</html>

{% if backend_language == 'javascript' %}
  {% if database == 'mongodb' %}
    {% include 'database/mongodb/mongo-config.js.j2' %}
    {% include 'database/mongodb/mongodb-init.js.j2' %}

  {% elif database == 'mysql' %}
    {% include 'database/mysql/mysql-config.js.j2' %}
    {% include 'database/mysql/mysql-init.js.j2' %}

  {% elif database == 'postgresql' %}
    {% include 'database/postgresql/postgres-config.js.j2' %}
    {% include 'database/postgresql/postgres-init.sql.j2' %}
    {% include 'database/postgresql/postgres-seed.js.j2' %}

  {% elif database == 'sqlite' %}
    {% include 'database/sqlite/sqlite-config.js.j2' %}
    {% include 'database/sqlite/sqlite-init.sql.j2' %}
    
  {% endif %}
  
{% elif backend_language == 'python' %}
  {% if database == 'mongodb' %}
    {% include 'database/mongodb/mongo-config.py.j2' %}
    {% include 'database/mongodb/mongodb-init.py.j2' %}

  {% elif database == 'mysql' %}
    {% include 'database/mysql/mysql-config.py.j2' %}
    {% include 'database/mysql/mysql-init.py.j2' %}

  {% elif database == 'postgresql' %}
    {% include 'database/postgresql/postgres-config.py.j2' %}
    {% include 'database/postgresql/postgres-init.sql.j2' %}
    {% include 'database/postgresql/postgres-seed.py.j2' %}

  {% elif database == 'sqlite' %}
    {% include 'database/sqlite/sqlite-config.py.j2' %}
    {% include 'database/sqlite/sqlite-init.sql.j2' %}
  
  {% endif %}

{% elif backend_language == 'java' %}
  {% if database == 'mongodb' %}
    {% include 'database/mongodb/mongo-config.java.j2' %}
    {% include 'database/mongodb/mongodb-init.java.j2' %}

  {% elif database == 'mysql' %}
    {% include 'database/mysql/mysql-config.java.j2' %}
    {% include 'database/mysql/mysql-init.java.j2' %}

  {% elif database == 'postgresql' %}
    {% include 'database/postgresql/postgres-config.java.j2' %}
    {% include 'database/postgresql/postgres-init.sql.j2' %}
    {% include 'database/postgresql/postgres-seed.java.j2' %}

  {% elif database == 'sqlite' %}
    {% include 'database/sqlite/sqlite-config.java.j2' %}
    {% include 'database/sqlite/sqlite-init.sql.j2' %}
    
  {% endif %}
  
{% endif %}




backup of template_render.py

import os
import logging
from jinja2 import Environment, FileSystemLoader, select_autoescape

# Setup logging configuration
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to capture detailed logs
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("template_renderer.log"),  # Log to file for persistent logs
        logging.StreamHandler()  # Also log to console
    ]
)

class TemplateRenderingError(Exception):
    """Custom exception for template rendering errors."""
    pass

def render_project_templates(details: dict):
    """
    Renders project templates based on the selected technologies.
    
    Args:
        details (dict): Project details including frontend, backend, database, and other configuration options.
    
    Raises:
        TemplateRenderingError: If template rendering fails.
    """
    logging.info("Starting template rendering...")
    
    try:
        # Define the template directory path
        template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../templates'))
        
        # Check if the template directory exists
        if not os.path.exists(template_dir):
            logging.error(f"Template directory does not exist: {template_dir}")
            raise TemplateRenderingError(f"Template directory does not exist: {template_dir}")

        # Initialize the Jinja2 environment
        env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml', 'j2'])
        )
        
        # Render common files
        render_template(env, 'common/README.md.j2', details, 'README.md')
        render_template(env, 'common/.gitignore.j2', details, '.gitignore')
        # render_template(env, 'common/LICENSE.j2', details, 'LICENSE')
        # render_template(env, 'common/Makefile.j2', details, 'Makefile')
        # render_template(env, 'common/.env.j2', details, '.env')
        # render_template(env, 'common/docker-compose.yml.j2', details, 'docker-compose.yml')        
        # Render frontend templates
        if details['frontend'] and details['frontend'].lower() != 'none':
            render_frontend_templates(env, details)
        
        # Render backend templates
        if details['backend'] and details['backend'].lower() != 'none':
            render_backend_templates(env, details)
        
        # Render database templates
        if details['database'] and details['database'].lower() != 'none':
            render_database_templates(env, details)
        
        logging.info("Template rendering completed successfully.")
    except Exception as e:
        logging.error(f"Error during template rendering: {str(e)}")
        raise TemplateRenderingError(f"Template rendering failed: {str(e)}") from e

def render_template(env: Environment, template_name: str, context: dict, output_path: str):
    """
    Renders a single template file with the given context.
    
    Args:
        env (Environment): The Jinja2 environment.
        template_name (str): The name of the template file.
        context (dict): The context to render the template with.
        output_path (str): The output file path.
    
    Raises:
        TemplateRenderingError: If the template cannot be rendered.
    """
    try:
        # Ensure context variables are defined
        context.setdefault('allowed_hosts', ['localhost'])  # Default to localhost if not set

        template = env.get_template(template_name)
        rendered_content = template.render(context)
        
        # Ensure the output directory exists
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # Write the rendered content to the output file
        with open(output_path, 'w') as f:
            f.write(rendered_content)
        logging.info(f"Rendered template '{template_name}' to '{output_path}'")
    except Exception as e:
        logging.error(f"Error rendering template '{template_name}': {str(e)}")
        raise TemplateRenderingError(f"Failed to render template '{template_name}'.") from e

def render_frontend_templates(env: Environment, details: dict):
    """Renders frontend-specific templates."""
    try:
        frontend = details['frontend'].lower()
        
        if frontend == 'react':
            render_template(env, 'frontend/react/config.js.j2', details, 'frontend/config.js')
            render_template(env, 'frontend/react/index.html.j2', details, 'frontend/index.html')
            render_template(env, 'frontend/react/index.js.j2', details, 'frontend/index.js')
            render_template(env, 'frontend/react/app.js.j2', details, 'frontend/app.js')
            render_template(env, 'frontend/react/package.json.j2', details, 'frontend/package.json')
        elif frontend == 'base':
             render_template(env, 'frontend/base/base.html.j2', details, 'frontend/base.html')
             render_template(env, 'frontend/base/main.css.j2', details, 'frontend/main.css')
             render_template(env, 'frontend/base/main.js.j2', details, 'frontend/main.js')
        elif frontend == 'angular':
            render_template(env, 'frontend/angular/angular.json.j2', details, 'frontend/angular.json')
            render_template(env, 'frontend/angular/app.component.css.j2', details, 'frontend/app.component.css')
            render_template(env, 'frontend/angular/app.component.ts.j2', details, 'frontend/src/app.component.ts')
            render_template(env, 'frontend/angular/app.module.ts.j2', details, 'frontend/src/app.module.ts')
            render_template(env, 'frontend/angular/index.html.j2', details, 'frontend/src/index.html')
            render_template(env, 'frontend/angular/main.ts.j2', details, 'frontend/src/main.ts')
            render_template(env, 'frontend/angular/package.json.j2', details, 'frontend/src/package.json')
            render_template(env, 'frontend/angular/styles.css.j2', details, 'frontend/src/styles.css')
        elif frontend == 'vue':
            render_template(env, 'frontend/vue/vue.config.js.j2', details, 'frontend/vue.config.js')
            render_template(env, 'frontend/vue/main.js.j2', details, 'frontend/src/main.js')
            render_template(env, 'frontend/vue/App.vue.j2', details, 'frontend/src/App.vue')
            render_template(env, 'frontend/vue/index.html.j2', details, 'frontend/public/index.html')
            render_template(env, 'frontend/vue/package.json.j2', details, 'frontend/public/package.json')
            render_template(env, 'frontend/vue/router.js.j2', details, 'frontend/public/router.js')
            render_template(env, 'frontend/vue/store.js.j2', details, 'frontend/public/store.js')
        else:
            logging.warning(f"Unknown frontend: {details['frontend']}")
            raise TemplateRenderingError(f"Unknown frontend: {details['frontend']}")
    except Exception as e:
        logging.error(f"Failed to render frontend templates for {details['frontend']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render frontend templates for {details['frontend']}.") from e

def render_backend_templates(env: Environment, details: dict):
    """Renders backend-specific templates."""
    try:
        backend = details['backend'].lower()
        
        if backend == 'django':
            render_template(env, 'backend/django/settings.py.j2', details, 'backend/settings.py')
            render_template(env, 'backend/django/urls.py.j2', details, 'backend/urls.py')
        elif backend == 'flask':
            render_template(env, 'backend/flask/app.py.j2', details, 'backend/app.py')
            render_template(env, 'backend/flask/config.py.j2', details, 'backend/config.py')
            render_template(env, 'backend/flask/requirements.txt.j2', details, 'backend/requirements.txt')
            render_template(env, 'backend/flask/run.py.j2', details, 'backend/run.py')
        elif backend == 'express':
            render_template(env, 'backend/express/app.js.j2', details, 'backend/app.js')
            render_template(env, 'backend/express/config.js.j2', details, 'backend/config.js')
            render_template(env, 'backend/express/routes.js.j2', details, 'backend/routes.js')
            render_template(env, 'backend/express/package.json.j2', details, 'backend/package.json')
        elif backend=='php':
            render_template(env,'backend/php/composer.json.j2',details,'backend/coposer.json')
            render_template(env,'backend/php/config.php.j2',details,'backend/config.php')
            render_template(env,'backend/php/index.php.j2',details,'backend/index.php')
            render_template(env,'backend/php/routes.php.j2',details,'backend/routes.php')
        elif backend=='spring':
            render_template(env,'backend/spring/application.properties.j2',details,'backend/application.properties')
            render_template(env,'backend/spring/Controller.java.j2',details,'backend/Controller.java')
            render_template(env,'backend/spring/MainApplication.java.j2',details,'backend/MainApplication.java')
            render_template(env,'backend/spring/pom.xml.j2',details,'backend/pom.xml')
            
        else:
            logging.warning(f"Unknown backend: {details['backend']}")
            raise TemplateRenderingError(f"Unknown backend: {details['backend']}")
    except Exception as e:
        logging.error(f"Failed to render backend templates for {details['backend']}: {str(e)}")
        raise TemplateRenderingError(f"Failed to render backend templates for {details['backend']}.") from e

def render_database_templates(env: Environment, details: dict):
    """Renders database-specific templates based on backend language and database choice."""
    try:
        backend_language = details.get('backend_language', '').lower()
        database = details.get('database', '').lower()

        if backend_language not in ['javascript', 'python', 'java']:
            logging.warning(f"Unknown backend language: {backend_language}")
            raise TemplateRenderingError(f"Unknown backend language: {backend_language}")

        if database == 'mongodb':
            if backend_language == 'javascript':
                render_template(env, 'database/mongodb/mongo-config.js.j2', details, 'backend/mongo-config.js')
                render_template(env, 'database/mongodb/mongodb-init.js.j2', details, 'backend/mongodb-init.js')
            elif backend_language == 'python':
                render_template(env, 'database/mongodb/mongo-config.py.j2', details, 'backend/mongo-config.py')
                render_template(env, 'database/mongodb/mongodb-init.py.j2', details, 'backend/mongodb-init.py')
            elif backend_language == 'java':
                render_template(env, 'database/mongodb/mongo-config.java.j2', details, 'backend/mongo-config.java')
                render_template(env, 'database/mongodb/mongodb-init.java.j2', details, 'backend/mongodb-init.java')

        elif database == 'mysql':
            if backend_language == 'javascript':
                render_template(env, 'database/mysql/mysql-config.js.j2', details, 'backend/mysql-config.js')
                render_template(env, 'database/mysql/mysql-init.js.j2', details, 'backend/mysql-init.js')
            elif backend_language == 'python':
                render_template(env, 'database/mysql/mysql-config.py.j2', details, 'backend/mysql-config.py')
                render_template(env, 'database/mysql/mysql-init.py.j2', details, 'backend/mysql-init.py')
            elif backend_language == 'java':
                render_template(env, 'database/mysql/mysql-config.java.j2', details, 'backend/mysql-config.java')
                render_template(env, 'database/mysql/mysql-init.java.j2', details, 'backend/mysql-init.java')

        elif database == 'postgresql':
            if backend_language == 'javascript':
                render_template(env, 'database/postgresql/postgres-config.js.j2', details, 'backend/postgres-config.js')
                render_template(env, 'database/postgresql/postgres-init.sql.j2', details, 'backend/postgres-init.sql')
                render_template(env, 'database/postgresql/postgres-seed.js.j2', details, 'backend/postgres-seed.js')
            elif backend_language == 'python':
                render_template(env, 'database/postgresql/postgres-config.py.j2', details, 'backend/postgres-config.py')
                render_template(env, 'database/postgresql/postgres-init.sql.j2', details, 'backend/postgres-init.sql')
                render_template(env, 'database/postgresql/postgres-seed.py.j2', details, 'backend/postgres-seed.py')
            elif backend_language == 'java':
                render_template(env, 'database/postgresql/postgres-config.java.j2', details, 'backend/postgres-config.java')
                render_template(env, 'database/postgresql/postgres-init.sql.j2', details, 'backend/postgres-init.sql')
                render_template(env, 'database/postgresql/postgres-seed.java.j2', details, 'backend/postgres-seed.java')

        elif database == 'sqlite':
            if backend_language == 'javascript':
                render_template(env, 'database/sqlite/sqlite-config.js.j2', details, 'backend/sqlite-config.js')
                render_template(env, 'database/sqlite/sqlite-init.sql.j2', details, 'backend/sqlite-init.sql')
            elif backend_language == 'python':
                render_template(env, 'database/sqlite/sqlite-config.py.j2', details, 'backend/sqlite-config.py')
                render_template(env, 'database/sqlite/sqlite-init.sql.j2', details, 'backend/sqlite-init.sql')
            elif backend_language == 'java':
                render_template(env, 'database/sqlite/sqlite-config.java.j2', details, 'backend/sqlite-config.java')
                render_template(env, 'database/sqlite/sqlite-init.sql.j2', details, 'backend/sqlite-init.sql')

        else:
            logging.warning(f"Unknown database: {database}")
            raise TemplateRenderingError(f"Unknown database: {database}")

        logging.info(f"Rendered database templates for {database} with {backend_language} backend.")
        
    except Exception as e:
        logging.error(f"Failed to render database templates for {details['database']} with {details['backend_language']} backend: {str(e)}")
        raise TemplateRenderingError(f"Failed to render database templates for {details['database']} with {details['backend_language']} backend.") from e


if __name__ == "__main__":
    # Example usage
    details = {
        'project_name': 'MyProject',
        'project_description': 'A sample project',
        'frontend': 'React',
        'backend': 'Django',
        'database': 'PostgreSQL',
        'secret_key': 'supersecretkey',
        'debug': True,
        'allowed_hosts': ['localhost', '127.0.0.1'],
        'database_engine': 'postgresql',
        'database_name': 'mydatabase',
        'database_user': 'user',
        'database_password': 'password',
        'database_host': 'localhost',
        'database_port': '5432',
        'api_url': 'http://localhost:8000',
        'repository_url': 'https://github.com/myusername/myproject',
        'license': 'MIT',
        'author': 'Your Name'
    }
    render_project_templates(details)
