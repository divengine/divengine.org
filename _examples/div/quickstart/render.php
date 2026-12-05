<?php
require 'vendor/autoload.php';

use divengine\div;

echo new div('hello.tpl', [
    'name' => 'Ada',
    'items' => ['models', 'templates', 'code'],
]);
