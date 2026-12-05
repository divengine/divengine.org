<?php
// Triggers run before and after a node is added, changed or deleted.
// One can change the node, or refuse it.
define('DIV_NODES_ROOT', __DIR__ . '/../data/');
require __DIR__ . '/../vendor/autoload.php';

use divengine\nodes;

$db = new nodes('shop/products');
$db->delSchema('shop/products');   // start empty
$db->addSchema('shop/products');

$db->addTrigger(DIV_NODES_TRIGGER_BEFORE_ADD, function ($node, $id) {
    if ($node['price'] <= 0) {
        echo "refused $id: the price must be positive\n";
        return DIV_NODES_ROLLBACK_TRANSACTION;
    }
    $node['code'] = strtoupper($id);   // what the trigger returns is saved
    return $node;
});

$db->addNode(['name' => 'Apple', 'price' => 10], 'apple');
$db->addNode(['name' => 'Ghost', 'price' => 0], 'ghost');

echo 'Saved: ', implode(', ', $db->getNodesID()), "\n";
print_r($db->getNode('apple'));
