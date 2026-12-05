<?php
error_reporting(E_ALL & ~E_DEPRECATED); // Functions 1.0.1 on PHP 8.4+: see the notes
require __DIR__ . '/../vendor/autoload.php';

use function divengine\{divide, conquer, map};

// divide() splits any value into pieces; conquer() joins pieces into one value
print_r(divide('Div'));
echo 'conquer([1, 2, 3]): ', conquer([1, 2, 3]), "\n";
echo "conquer(['a', 'b']): ", conquer(['a', 'b']), "\n";
echo 'conquer of two objects: ', json_encode(conquer([(object) ['a' => 1], (object) ['b' => 2]])), "\n";

// map() reshapes objects: rename, compute, or set fixed values
$people = [(object) ['first' => 'Ada', 'born' => 1815], (object) ['first' => 'Alan', 'born' => 1912]];
$cards = map($people, [
    'name' => 'first',
    'age_in_2026' => fn ($p) => 2026 - $p->born,
    'kind' => fn () => 'person',
]);
echo json_encode($cards), "\n";
