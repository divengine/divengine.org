<?php

use divengine\ways;

ways::listen('/hello/{name}', function ($data, $args) {
    echo "Hello {$args['name']}\n";
}, 'hello');
