<?php
// A dialect saved from Dialector (Save) is a file. A template names it in its
// first line, @_DIALECT, so templates in different dialects live side by side.
require __DIR__ . '/../vendor/autoload.php';

use divengine\div;

$order = ['customer' => 'Ada', 'items' => [
    ['name' => 'Apple', 'units' => 3],
    ['name' => 'Pear', 'units' => 2],
]];

echo "templates/order.erb, in the dialect of dialects/erb.dialect:\n";
echo new div('templates/order.erb', $order);
echo "templates/order.tpl, in Div's own syntax:\n";
echo new div('templates/order.tpl', $order);
