<?php
// An indexer says which text of each node is indexed; search() finds the nodes
// with the words of a phrase, and the beginnings of words too.
define('DIV_NODES_ROOT', __DIR__ . '/../data/');
require __DIR__ . '/../vendor/autoload.php';

use divengine\nodes;

$db = new nodes('shop/notes');
$db->delSchema('shop/notes');   // start empty
$db->addSchema('shop/notes');

$db->addIndexer('text', function ($note) {
    return $note['title'] . ' ' . $note['body'];
});

$db->addNode(['title' => 'Kickoff', 'body' => 'Meeting with Acme about the roadmap'], 'n1');
$db->addNode(['title' => 'Invoice', 'body' => 'Send the invoice to Globex'], 'n2');
$db->addNode(['title' => 'Roadmap', 'body' => 'Acme wants the new release in March'], 'n3');

foreach (['acme roadmap', 'invo'] as $phrase) {
    echo "$phrase:\n";
    foreach ($db->search($phrase) as $hit) {
        echo "  {$hit['id']}  score {$hit['score']}  ", $db->getNode($hit['id'])['title'], "\n";
    }
}
