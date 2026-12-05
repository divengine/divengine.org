<?php
require __DIR__ . '/../vendor/autoload.php';

use divengine\laze;

laze::define('GREETING', fn () => 'Hello');

// Before the first read, a value can still be replaced (a test can mock it)
laze::define('GREETING', fn () => 'Hi');
echo laze::read('GREETING'), "\n";

// After it, the value is fixed: a new definition is ignored
laze::define('GREETING', fn () => 'Bye');
echo laze::read('GREETING'), "\n";
