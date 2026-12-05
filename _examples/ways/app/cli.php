<?php
// php cli.php hello Ada  ->  the way /hello/Ada
require __DIR__ . '/ways.php';

divengine\ways::bootstrap();
echo '[control points run: ' . divengine\ways::getTotalExecutions() . "]\n";
