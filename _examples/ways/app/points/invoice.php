<?php

use divengine\ways;

// "require" runs load-customer before invoice, whatever way was asked
ways::listen('/invoice', function ($data) {
    echo "Invoice for {$data['customer']}\n";
}, [
    ways::PROPERTY_ID => 'invoice',
    'require' => 'load-customer',
]);

ways::listen('/customers/current', function () {
    return ['customer' => 'Ada Lovelace'];
}, 'load-customer');
