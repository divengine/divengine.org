<?php
// Dialector's "Generate PHP Code" gives define() lines. Loaded before Div,
// they change the syntax of every template of the program.
require __DIR__ . '/../dialects/blade.php';
require __DIR__ . '/../vendor/autoload.php';

use divengine\div;

echo new div('templates/order.blade', ['customer' => 'Grace', 'items' => [
    ['name' => 'Lemon', 'units' => 6],
    ['name' => 'Fig', 'units' => 4],
]]);
