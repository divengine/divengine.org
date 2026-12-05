<?php
require __DIR__ . '/../vendor/autoload.php';

use divengine\matrix;

// A cell can hold a function of its row, its column and the matrix
$amount = fn ($row, $col, matrix $m) => $m->get($row, 1) * $m->get($row, 2);
$total = fn ($row, $col, matrix $m) => array_sum($m->vertical($col, 1, $row - 1));

$order = new matrix([
    ['Product', 'Price', 'Qty', 'Amount'],
    ['Apple',   10,      2,     $amount],
    ['Banana',  35,      3,     $amount],
    ['Orange',  6,       10,    $amount],
    ['Total',   '',      '',    $total],
]);

echo $order;

// Change one price: the amount and the total follow
$order->{'1.1'} = 20;

echo "\nApple now costs 20:\n";
echo $order;
