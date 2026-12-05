<?php
error_reporting(E_ALL & ~E_DEPRECATED); // Functions 1.0.1 on PHP 8.4+: see the notes
require __DIR__ . '/../vendor/autoload.php';

use function divengine\{string, boolean, len, teaser, int_or_default, first_not_empty, remove_accents};

// Conversions that take any value and always return the type they promise
foreach ([42, true, ['a' => 1], null] as $value) {
    echo str_pad(json_encode($value), 10), ' string() => "', string($value), "\"\n";
}

echo "boolean('false'): ", var_export(boolean('false'), true), "\n";
echo "len(12345): ", len(12345), ", len('ñandú'): ", len('ñandú'), "\n";
echo "int_or_default('', 5): ", int_or_default('', 5), ", int_or_default('12', 5): ", int_or_default('12', 5), "\n";
echo 'first_not_empty(null, "", "x"): ', first_not_empty(null, '', 'x'), "\n";
echo "remove_accents('Canción'): ", remove_accents('Canción'), "\n";
echo 'teaser(): ', teaser('Div separates the template from the code that fills it.', 30), "\n";
