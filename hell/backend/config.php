# templates/backend/php/config.php.j2

<?php

return [
    'settings' => [
        'displayErrorDetails' => ,
        'logErrorDetails' => ,
        'logErrors' => ,
        'db' => [
            'driver' => 'mysql',
            'host' => '',
            'database' => '',
            'username' => '',
            'password' => '',
            'charset' => 'utf8',
            'collation' => 'utf8_unicode_ci',
            'prefix' => '',
        ],
    ],
];