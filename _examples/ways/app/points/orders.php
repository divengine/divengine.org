<?php

use divengine\ways;

// {id|is_int} matches only when is_int() accepts the value
ways::listen('/orders/{id|is_int}', function ($data, $args) {
    echo "Order #{$args['id']}\n";
}, 'order');
