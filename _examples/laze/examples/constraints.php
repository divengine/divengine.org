<?php
require __DIR__ . '/../vendor/autoload.php';

use divengine\laze;

// A constraint checks every value when it is evaluated
laze::constraint('APP_PORT must be an integer', function ($key, $value) {
    return $key !== 'APP_PORT' || is_int($value);
});

// The port comes from a text file, so it is a string: the read fails
laze::define('APP_PORT', fn () => '8080');

try {
    echo laze::read('APP_PORT'), "\n";
} catch (Exception $e) {
    echo $e->getMessage(), "\n";
}

// Nothing was stored, so the value can be defined again, correctly
laze::define('APP_PORT', fn () => (int) '8080');
echo laze::read('APP_PORT'), "\n";
