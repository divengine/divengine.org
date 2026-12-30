<?php
// A reference ties a property of one schema to the ids of another.
// Deleting a customer deletes the orders that point to it.
define('DIV_NODES_ROOT', __DIR__ . '/../data/');
require __DIR__ . '/../vendor/autoload.php';

use divengine\nodes;

$db = new nodes('shop');
$db->delSchema('shop');   // start empty
$db->addSchema('shop/customers');
$db->addSchema('shop/orders');

$db->addReference([
    'schema' => 'shop/orders',            // orders.customer ...
    'property' => 'customer',
    'foreign_schema' => 'shop/customers', // ... holds a customer id
    'delete_cascade' => true,
]);

$db->addNode(['name' => 'Ada'], 'ada', 'shop/customers');
$db->addNode(['name' => 'Linus'], 'linus', 'shop/customers');
$db->addNode(['customer' => 'ada', 'total' => 120], 'order-1', 'shop/orders');
$db->addNode(['customer' => 'linus', 'total' => 80], 'order-2', 'shop/orders');
$db->addNode(['customer' => 'ada', 'total' => 45], 'order-3', 'shop/orders');

$orders = $db->getIds('shop/orders');
sort($orders);
echo 'Orders: ', implode(', ', $orders), "\n";

$db->delNode('ada', 'shop/customers');
$orders = $db->getIds('shop/orders');
sort($orders);
echo 'After deleting ada: ', implode(', ', $orders), "\n";
