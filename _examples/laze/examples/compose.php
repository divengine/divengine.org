<?php
require __DIR__ . '/../vendor/autoload.php';

use divengine\laze;

// Values can be built from other values, in any order of definition
laze::define('GREETING', fn () => laze::read('FORMAT')(laze::read('NAME')));
laze::define('NAME', fn () => 'Ada');

// A value can be a function: here, the closure returns a closure
laze::define('FORMAT', fn () => fn (string $name) => "Welcome, $name!");

echo laze::read('GREETING'), "\n";
