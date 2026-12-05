<?php

use divengine\ways;

// The control point does not know that a plugin exists
ways::listen('/welcome', function ($data) {
    echo "Welcome, {$data['user']}\n";
}, 'welcome');
