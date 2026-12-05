<?php
// The control points of the example app. index.php (HTTP), cli.php (command line)
// and direct.php (PHP code) all load this one file.

require __DIR__ . '/../vendor/autoload.php';

foreach (['hello', 'orders', 'contact', 'report', 'invoice', 'login'] as $point) {
    require __DIR__ . "/points/$point.php";
}

// A controller class: its id and its ways are written in its comments
divengine\ways::register(__DIR__ . '/Greeter.php');

// A plugin that hooks into the welcome control point
require __DIR__ . '/welcome.php';
require __DIR__ . '/plugin.php';
