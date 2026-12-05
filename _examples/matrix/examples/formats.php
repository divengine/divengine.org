<?php
require __DIR__ . '/../vendor/autoload.php';

use divengine\matrix;

$team = new matrix([
    ['Name',  'Role',      'Since'],
    ['Ada',   'Engineer',  2019],
    ['Grace', 'Architect', 2016],
]);

// true: the first row holds the column names
echo $team->formatMarkdown(true), "\n";
echo $team->formatJSON(true), "\n\n";
echo $team->formatYAML(true);
