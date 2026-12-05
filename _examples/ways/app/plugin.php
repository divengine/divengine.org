<?php

use divengine\ways;

// Runs before "welcome" and changes the data it receives
ways::hook(ways::BEFORE_RUN, 'welcome', function ($data) {
    $data['user'] = 'Grace (set by the plugin)';
    return $data;
});
