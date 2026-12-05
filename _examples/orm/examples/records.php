<?php
require __DIR__ . '/../connect.php';

use divengine\orm;

// The mapping is a class hierarchy: a schema, a record of a table in it,
// and the class that receives the rows.
class Shop extends orm
{
    protected $__map_type = self::SCHEMA;
    protected $__map_schema = 'shop';
    protected $__map_identity = 'id = :id';
}

class PersonMap extends Shop
{
    protected $__map_name = 'person';
    protected $__map_class = Person::class;
}

class Person extends PersonMap
{
    protected $__map_type = self::RECORD;
    public $id = self::AUTOMATIC;   // the database gives it
    public $firstName;              // column first_name
    public $email;
    public $created = self::AUTOMATIC;  // so is this one (a default)
}

class People extends PersonMap
{
    protected $__map_type = self::TABLE;
}

// Insert: the row comes back with what the database filled in
$ada = new Person(['first_name' => 'Ada', 'email' => 'ada@example.com']);
$ada->insert();
echo "Inserted: #$ada->id $ada->firstName, created $ada->created\n";

(new Person(['first_name' => 'Linus']))->insert();
(new Person(['first_name' => 'Grace', 'email' => 'grace@example.com']))->insert();

// A table map loads rows as Person objects
$people = new People();
$people->load();
echo 'Loaded ', $people->count(), " people:\n";
$people->each(function (Person $p) {
    printf("  #%d %-6s %s\n", $p->id, $p->firstName, $p->email ?? '(no email)');
});

$found = $people->getFirstItem('email LIKE ?', ['grace@%']);
echo 'First with a grace@ email: ', get_class($found), " #$found->id $found->firstName\n";
