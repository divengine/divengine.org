<?php
require __DIR__ . '/vendor/autoload.php';

use divengine\ways;

ways::listen('/hello/{name}', function ($data, $args) {
    echo "Hello {$args['name']}\n";
});

ways::bootstrap();
