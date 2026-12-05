<?php

use divengine\ways;

// Only an HTTP POST reaches this way
ways::listen('post://contact', function () {
    echo "Message received\n";
}, 'contact');
