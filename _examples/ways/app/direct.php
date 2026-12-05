<?php
// Call a control point from PHP code, with data, and read what it returns.
require __DIR__ . '/ways.php';

use divengine\ways;

// The same control point the command line and the web reach
ways::invoke('/hello/Ada');

// Pass data in, get data back
ways::listen('/price/{amount|is_int}', function ($data, $args) {
    return ['net' => (int) $args['amount'], 'gross' => (int) $args['amount'] * (1 + $data['vat'])];
}, 'price');

$result = ways::invoke('/price/100', ['vat' => 0.21]);
echo json_encode($result), "\n";
