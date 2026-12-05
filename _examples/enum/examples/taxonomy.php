<?php
// Enums can inherit from each other: a taxonomy. A function can ask for
// a whole branch, and instanceof tells the branch of a value.
require __DIR__ . '/../vendor/autoload.php';

use divengine\enum;

abstract class Temperature extends enum {}
abstract class Extreme extends Temperature {}
class Fire extends Extreme {}
class Ice extends Extreme {}
abstract class Normal extends Temperature {}
class Hot extends Normal {}
class Cool extends Normal {}
class Cold extends Normal {}

function alarm(Extreme $t): string      // only the extreme ones
{
    return $t instanceof Fire ? 'Call the fire department' : 'Warm up';
}

function advice(Temperature $t): string // any of them
{
    if ($t instanceof Extreme) {
        return alarm($t);
    }
    return $t instanceof Cold ? 'Wear a coat' : 'Enjoy the day';
}

foreach ([new Fire(), new Ice(), new Hot(), new Cool(), new Cold()] as $t) {
    printf("%-5s %-8s %s\n", get_class($t), get_parent_class($t), advice($t));
}

try {
    alarm(new Cool());
} catch (TypeError $e) {
    echo "alarm(Cool) refused: Cool is Normal, not Extreme\n";
}
