<?php

use divengine\ways;

// The control point runs only when every rule returns true
ways::rule('is-admin-section', function ($data, $args) {
    return $args['section'] === 'admin';
});

ways::listen('/{section}/login', function ($data, $args) {
    echo "Login form of the {$args['section']} section\n";
}, [
    ways::PROPERTY_ID => 'login',
    ways::PROPERTY_RULES => ['is-admin-section'],
]);
