# templates/backend/php/index.php.j2

<?php

require 'vendor/autoload.php';

use Slim\Factory\AppFactory;

$app = AppFactory::create();



$app->run();