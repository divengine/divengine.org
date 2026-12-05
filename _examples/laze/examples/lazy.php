<?php
require __DIR__ . '/../vendor/autoload.php';

use divengine\laze;

// Defining costs nothing: the closure does not run yet
laze::define('DB_DSN', function () {
    echo "(reading the configuration)\n";
    return 'pgsql:host=db;dbname=shop';
});

echo "Defined. Evaluated yet? ", laze::evaluated('DB_DSN') ? 'yes' : 'no', "\n";

// The first read runs the closure, the next ones reuse the value
echo laze::read('DB_DSN'), "\n";
echo laze::read('DB_DSN'), "\n";
