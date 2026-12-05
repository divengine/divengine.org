<?php
require __DIR__ . '/../connect.php';

use divengine\orm;

class Shop extends orm
{
    protected $__map_type = self::SCHEMA;
    protected $__map_schema = 'shop';
    protected $__map_identity = 'id = :id';   // how a row is found again
}

class Person extends Shop
{
    protected $__map_type = self::RECORD;
    protected $__map_name = 'person';
    public $id = self::AUTOMATIC;
    public $firstName;
    public $email;
    public $created = self::AUTOMATIC;
}

class People extends Shop
{
    protected $__map_type = self::TABLE;
    protected $__map_name = 'person';
    protected $__map_class = Person::class;
}

foreach (['Ada', 'Linus', 'Grace'] as $name) {
    (new Person(['first_name' => $name]))->insert();
}

$people = new People();
$grace = $people->getFirstItem('first_name = ?', ['Grace']);
$grace->email = 'grace@example.com';
$grace->save();      // UPDATE shop.person ... WHERE id = :id

$linus = $people->getFirstItem('first_name = ?', ['Linus']);
$linus->delete();    // DELETE FROM shop.person WHERE id = :id

foreach ($people->getAll('id > ?', [0]) as $p) {
    printf("#%d %-6s %s\n", $p->id, $p->firstName, $p->email ?? '(no email)');
}
