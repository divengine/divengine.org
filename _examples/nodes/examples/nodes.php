<?php
// Nodes keeps each value in a file of a folder (a schema), with no database server.
define('DIV_NODES_ROOT', __DIR__ . '/../data/');
require __DIR__ . '/../vendor/autoload.php';

use divengine\nodes;

$db = new nodes('shop/contacts');
$db->delSchema('shop/contacts');   // start empty
$db->addSchema('shop/contacts');

$db->addNode(['name' => 'Ada', 'age' => 36], 'ada');
$db->addNode(['name' => 'Linus', 'age' => 29], 'linus');
$db->addNode(['name' => 'Grace', 'age' => 45], 'grace');

// setNode completes the node: new keys are added, the others kept
$db->setNode('ada', ['email' => 'ada@example.com']);
print_r($db->getNode('ada'));

// a condition over the fields, sorted by one of them, at most 10
$older = $db->getNodes(['where' => '{age} > 30', 'order' => 'age', 'limit' => 10]);
echo 'Older than 30: ', implode(', ', array_keys($older)), "\n";
echo 'Count: ', $db->getCount(), "\n";

// each node is a file; a .lock stays while this object holds the node it read
echo "Files in data/shop/contacts:\n";
foreach (scandir(DIV_NODES_ROOT . 'shop/contacts') as $file) {
    if ($file[0] !== '.') echo "  $file\n";
}
