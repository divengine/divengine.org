<?php
require __DIR__ . '/../vendor/autoload.php';

use divengine\matrix;

// Two matrices: prices, and a quote whose cells read the prices
$prices = new matrix([
    ['Item',  'Unit price'],
    ['Hour',  50],
    ['Visit', 80],
]);

$quote = new matrix([
    ['Item',  'Qty', 'Cost'],
    ['Hour',  6,     fn ($r, $c, matrix $m) => $m->get($r, 1) * $prices->get(1, 1)],
    ['Visit', 2,     fn ($r, $c, matrix $m) => $m->get($r, 1) * $prices->get(2, 1)],
]);

echo $quote;

// Raise the hourly price in the other matrix: the quote is recalculated
$prices->set(1, 1, 60);

echo "\nThe hour now costs 60:\n";
echo $quote;
