flask_app/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── user_routes.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── request_logger.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── user_service.py
│   ├── templates/
│   │   └── base.html
│   ├── static/
│       ├── css/
│       ├── js/
│       └── images/
├── migrations/
│   ├── alembic.ini
│   ├── versions/
├── tests/
│   ├── __init__.py
│   ├── test_user.py
├── .env
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── setup.py
├── run.py
└── README.md

------>app/__init__.py

from flask import Flask
from app.config import Config
from app.middleware import register_middlewares
from app.routes import register_routes
from app.models import db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    register_middlewares(app)
    register_routes(app)

    return app

--------->app/config.py
import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "default_secret")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///app.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    LOGGING_LEVEL = os.getenv("LOGGING_LEVEL", "INFO")

----------->app/routes/__init__.py
from flask import Blueprint

def register_routes(app):
    from app.routes.user_routes import user_bp

    app.register_blueprint(user_bp)

--------->app/routes/user_routes.py
from flask import Blueprint, jsonify

user_bp = Blueprint('user', __name__)

@user_bp.route('/users', methods=['GET'])
def get_users():
    return jsonify({"message": "List of users"}), 200


----------->app/models/__init__.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import models here to ensure they are registered with SQLAlchemy
from app.models.user import User


----------->app/models/user.py
from app.models import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    def __repr__(self):
        return f"<User {self.username}>"


------->app/middleware/__init__.py
from flask import request

def register_middlewares(app):
    from app.middleware.request_logger import request_logger

    app.before_request(request_logger)


------->app/middleware/request_logger.py
import logging

def request_logger():
    logging.info(f"Request made to: {request.url}")

-------->requirements.txt
Flask==2.1.0
Flask-SQLAlchemy==2.5.1
python-dotenv==0.19.0



------>setup.py
from setuptools import find_packages, setup

setup(
    name='flask_app',
    version='0.1',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'Flask',
        'Flask-SQLAlchemy',
        'python-dotenv',
    ],
    entry_points={
        'console_scripts': [
            'flask_app=run:app'
        ],
    },
)

---------->run.py
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


--------->.gitignore
.env
*.pyc
__pycache__/
instance/
.mypy_cache/
.pytest_cache/
.coverage
*.db
*.sqlite3

----->Dockerfile
# Use the official lightweight Python image.
FROM python:3.9-slim

# Set the working directory.
WORKDIR /app

# Install the dependencies.
COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

# Copy the content of the local directory to the working directory.
COPY . .

# Expose the port the app runs on.
EXPOSE 5000

# Run the application.
CMD ["python", "run.py"]


------>docker-compose.yml
version: '3'
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
      - DATABASE_URL=sqlite:///app.db
    volumes:
      - .:/app
    depends_on:
      - db
  db:
    image: postgres:13
    environment:
      POSTGRES_USER: example
      POSTGRES_PASSWORD: example
      POSTGRES_DB: flask_db
    ports:
      - "5432:5432"


--------> .env

SECRET_KEY=your_secret_key
DATABASE_URL=postgresql://example:example@db:5432/flask_db
LOGGING_LEVEL=DEBUG


------>README.md
# Flask App

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/flask_app.git
cd flask_app
```

-------------------------------------------------------------------------------------Project other guides
-------------------------------------------------------------
----->1. Install dependencies

pip install -r requirements.txt
------>2. Run the application
python run.py
------>3. Docker
docker-compose up --build
------>4. Running Tests
pytest



===============================================================================
database configuration  for flask 
================================================================================

Here's how to configure databases for your Flask application, including PostgreSQL, MySQL, MongoDB, and SQLite. Each setup includes necessary dependencies, environment configurations, and usage in the Flask application.

### 1. **PostgreSQL Configuration**

**Dependencies:**
Install the necessary PostgreSQL packages:

```bash
pip install psycopg2-binary Flask-SQLAlchemy
```

**Configuration (`config.py`):**
Create a `config.py` file to store your PostgreSQL connection details:

```python
import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'postgresql://username:password@localhost:5432/yourdatabase')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

**Environment Configuration (`.env`):**
Add PostgreSQL credentials to your `.env` file:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/yourdatabase
```

**Usage (`app.py`):**
In your Flask application, use the configuration:

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)

@app.route('/')
def index():
    return "PostgreSQL connected"

if __name__ == '__main__':
    app.run(debug=True)
```

### 2. **MySQL Configuration**

**Dependencies:**
Install the necessary MySQL packages:

```bash
pip install mysqlclient Flask-SQLAlchemy
```

**Configuration (`config.py`):**
Update the `config.py` file for MySQL:

```python
import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'mysql://username:password@localhost:3306/yourdatabase')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

**Environment Configuration (`.env`):**
Add MySQL credentials:

```env
DATABASE_URL=mysql://username:password@localhost:3306/yourdatabase
```

**Usage (`app.py`):**
Connect your Flask application to MySQL:

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)

@app.route('/')
def index():
    return "MySQL connected"

if __name__ == '__main__':
    app.run(debug=True)
```

### 3. **MongoDB Configuration**

**Dependencies:**
Install the necessary MongoDB packages:

```bash
pip install Flask-PyMongo
```

**Configuration (`config.py`):**
Create a MongoDB configuration:

```python
import os

class Config:
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/yourdatabase')
```

**Environment Configuration (`.env`):**
Add MongoDB credentials:

```env
MONGO_URI=mongodb://localhost:27017/yourdatabase
```

**Usage (`app.py`):**
Use the configuration to connect Flask with MongoDB:

```python
from flask import Flask
from flask_pymongo import PyMongo
from config import Config
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

mongo = PyMongo(app)

@app.route('/')
def index():
    return "MongoDB connected"

if __name__ == '__main__':
    app.run(debug=True)
```

### 4. **SQLite Configuration**

SQLite is the default and simplest configuration for Flask.

**Dependencies:**
No additional dependencies are required beyond `Flask-SQLAlchemy`, which you may already have installed.

**Configuration (`config.py`):**
Update the configuration to use SQLite:

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{BASE_DIR / "yourdatabase.db"}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

**Usage (`app.py`):**
Set up the Flask application to connect to SQLite:

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)

@app.route('/')
def index():
    return "SQLite connected"

if __name__ == '__main__':
    app.run(debug=True)
```

### **Final Notes**

- **Environment Variables**: Use the `.env` file to manage sensitive information and database connection strings securely.
- **Flask Extensions**: Flask provides various extensions like `Flask-SQLAlchemy` for SQL databases and `Flask-PyMongo` for MongoDB, making it easier to connect and manage database operations.
- **Modular Configuration**: The `config.py` file centralizes your database configurations, making it easier to switch databases or modify settings across environments (development, production).

By following these steps, your Flask application will be set up to connect with different databases efficiently, ensuring a robust and flexible backend configuration.