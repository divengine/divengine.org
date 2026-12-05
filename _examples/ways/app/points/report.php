<?php

use divengine\ways;

// Two control points on one way: what the first returns, the second receives
ways::listen('/report', function () {
    return ['orders' => 3, 'total' => 120];
}, 'load-report');

ways::listen('/report', function ($data) {
    echo "{$data['orders']} orders, {$data['total']} EUR\n";
}, 'show-report');
