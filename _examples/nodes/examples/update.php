<?php
// setNode() can take a function: it receives the node as stored and returns
// the change. Nodes waits for its turn in a queue on disk, so two processes
// changing the same node do not overwrite each other.
define('DIV_NODES_ROOT', __DIR__ . '/../data/');
require __DIR__ . '/../vendor/autoload.php';

use divengine\nodes;

$db = new nodes('shop/stock');
$db->delSchema('shop/stock');   // start empty
$db->addSchema('shop/stock');

$db->addNode(['product' => 'apple', 'units' => 10], 'apple');

foreach ([3, 4, 5] as $sold) {
    $db->setNode('apple', function ($node) use ($sold) {
        if ($node['units'] < $sold) {
            echo "cannot sell $sold, only {$node['units']} left\n";
            return [];                        // no change
        }
        echo "sold $sold\n";
        return ['units' => $node['units'] - $sold];
    });
}

echo 'Units left: ', $db->getNode('apple')['units'], "\n";
