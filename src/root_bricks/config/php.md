To create a well-structured PHP application with support for various databases, error handling, and logging, it's important to adhere to best practices. Here's a guide to structuring a PHP project, along with configurations for MySQL, PostgreSQL, MongoDB, and SQLite, and the integration of error handling and logging.

### 1. **PHP Project Structure Overview**

```plaintext
php_project/
├── public/
│   ├── index.php
│   ├── .htaccess
├── src/
│   ├── config/
│   │   ├── database.php
│   │   ├── config.php
│   │   ├── errorHandling.php
│   │   ├── logger.php
│   ├── controllers/
│   │   ├── HomeController.php
│   │   ├── UserController.php
│   ├── models/
│   │   ├── User.php
│   │   └── Database.php
│   ├── views/
│       ├── header.php
│       ├── footer.php
│       ├── home.php
├── logs/
│   ├── app.log
├── .env
├── composer.json
├── composer.lock
├── vendor/
└── README.md
```

### 2. **Database Configuration**

#### a. **MySQL Configuration**

**Dependencies:**
Install the PDO extension for MySQL via `composer`:

```bash
composer require ext-pdo_mysql
```

**Database Configuration (`src/config/database.php`):**

```php
<?php
// src/config/database.php

return [
    'driver' => 'mysql',
    'host' => getenv('DB_HOST'),
    'database' => getenv('DB_DATABASE'),
    'username' => getenv('DB_USERNAME'),
    'password' => getenv('DB_PASSWORD'),
    'charset' => 'utf8mb4',
    'collation' => 'utf8mb4_unicode_ci',
    'prefix' => '',
];
```

**Environment Configuration (`.env`):**

```env
DB_DRIVER=mysql
DB_HOST=localhost
DB_DATABASE=yourdatabase
DB_USERNAME=yourusername
DB_PASSWORD=yourpassword
```

**Usage:**
Connect to the database using PDO in your models:

```php
<?php
// src/models/Database.php

class Database {
    private $pdo;

    public function __construct() {
        $config = require __DIR__ . '/../config/database.php';
        $dsn = "{$config['driver']}:host={$config['host']};dbname={$config['database']};charset={$config['charset']}";
        $this->pdo = new PDO($dsn, $config['username'], $config['password']);
    }

    public function getConnection() {
        return $this->pdo;
    }
}
```

#### b. **PostgreSQL Configuration**

**Dependencies:**
Install the PDO extension for PostgreSQL:

```bash
composer require ext-pdo_pgsql
```

**Database Configuration (`src/config/database.php`):**

```php
<?php
// src/config/database.php

return [
    'driver' => 'pgsql',
    'host' => getenv('DB_HOST'),
    'database' => getenv('DB_DATABASE'),
    'username' => getenv('DB_USERNAME'),
    'password' => getenv('DB_PASSWORD'),
    'charset' => 'utf8',
    'prefix' => '',
];
```

**Environment Configuration (`.env`):**

```env
DB_DRIVER=pgsql
DB_HOST=localhost
DB_DATABASE=yourdatabase
DB_USERNAME=yourusername
DB_PASSWORD=yourpassword
```

#### c. **MongoDB Configuration**

**Dependencies:**
Use MongoDB PHP driver:

```bash
composer require mongodb/mongodb
```

**Database Configuration (`src/config/database.php`):**

```php
<?php
// src/config/database.php

return [
    'driver' => 'mongodb',
    'dsn' => getenv('MONGO_DSN'),
    'database' => getenv('MONGO_DB'),
];
```

**Environment Configuration (`.env`):**

```env
MONGO_DSN=mongodb://localhost:27017
MONGO_DB=yourdatabase
```

**Usage:**
Connect to MongoDB using the MongoDB client:

```php
<?php
// src/models/Database.php

require 'vendor/autoload.php';

class Database {
    private $client;
    private $db;

    public function __construct() {
        $config = require __DIR__ . '/../config/database.php';
        $this->client = new MongoDB\Client($config['dsn']);
        $this->db = $this->client->{$config['database']};
    }

    public function getConnection() {
        return $this->db;
    }
}
```

#### d. **SQLite Configuration**

**Dependencies:**
SQLite uses the PDO extension:

```bash
composer require ext-pdo_sqlite
```

**Database Configuration (`src/config/database.php`):**

```php
<?php
// src/config/database.php

return [
    'driver' => 'sqlite',
    'database' => __DIR__ . '/../../database/yourdatabase.sqlite',
    'prefix' => '',
];
```

**Environment Configuration (`.env`):**

```env
DB_DRIVER=sqlite
```

### 3. **Error Handling**

**Error Handling Configuration (`src/config/errorHandling.php`):**

```php
<?php
// src/config/errorHandling.php

ini_set('display_errors', 0);
ini_set('log_errors', 1);
ini_set('error_log', __DIR__ . '/../../logs/app.log');

set_error_handler(function($errno, $errstr, $errfile, $errline) {
    throw new ErrorException($errstr, 0, $errno, $errfile, $errline);
});

set_exception_handler(function($exception) {
    error_log($exception->getMessage());
    http_response_code(500);
    echo "Something went wrong! Please try again later.";
});

register_shutdown_function(function() {
    $error = error_get_last();
    if ($error) {
        error_log(print_r($error, true));
    }
});
```

**Usage:**
Include error handling configuration in your main entry file:

```php
<?php
// public/index.php

require __DIR__ . '/../vendor/autoload.php';
require __DIR__ . '/../src/config/errorHandling.php';

$app = new YourApplication();

// Your routing and application logic here

$app->run();
```

### 4. **Logging**

**Logger Configuration (`src/config/logger.php`):**

```php
<?php
// src/config/logger.php

use Monolog\Logger;
use Monolog\Handler\StreamHandler;

$logger = new Logger('app');
$logger->pushHandler(new StreamHandler(__DIR__ . '/../../logs/app.log', Logger::DEBUG));

return $logger;
```

**Usage:**
Use the logger in your controllers or services:

```php
<?php
// src/controllers/HomeController.php

$logger = require __DIR__ . '/../config/logger.php';

class HomeController {
    public function index() {
        global $logger;
        $logger->info("HomeController index method called");
        echo "Welcome to the Home Page!";
    }
}
```

### 5. **Environment Setup**

1. **Install PHP**: Ensure you have PHP installed, preferably PHP 7.4 or later.
2. **Composer**: Install [Composer](https://getcomposer.org/), the dependency manager for PHP.
3. **Environment Variables**: Create a `.env` file to store environment-specific configurations like database credentials.
4. **Directory Permissions**: Ensure that the `logs` directory is writable by the web server to allow for logging.
5. **Start Development Server**: Use PHP’s built-in server for development:

```bash
php -S localhost:8000 -t public
```

### **Final Notes**

- **Modular Configuration**: The `config/` directory holds all your configuration files, making it easier to manage and modify settings as needed.
- **Error Handling**: Centralized error and exception handling ensures that all errors are logged and a user-friendly message is displayed.
- **Logging**: Monolog is a powerful logging library that integrates seamlessly with PHP applications, allowing for extensive logging capabilities.

This structure and configuration will help you build a robust, scalable, and maintainable PHP application.