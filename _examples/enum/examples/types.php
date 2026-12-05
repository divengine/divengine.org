<?php
// Each value is a class. A type hint accepts the values of its enum and
// refuses the rest, even when two constants would have had the same number.
require __DIR__ . '/../vendor/autoload.php';

use divengine\enum;

abstract class Temperature extends enum {}
class Hot extends Temperature {}
class Cold extends Temperature {}

abstract class Weapon extends enum {}
class Fire extends Weapon {}
class Ice extends Weapon {}

function dress(Temperature $t): string
{
    return $t instanceof Cold ? 'Wear a coat' : 'Wear a T-shirt';
}

echo dress(new Cold()), "\n";
echo dress(new Hot()), "\n";

try {
    echo dress(new Ice()), "\n";
} catch (TypeError $e) {
    echo "Refused: Ice is a Weapon, not a Temperature\n";
}

// The value is the class name, unless the class gives one
echo 'Value of Cold: ', new Cold(), "\n";
