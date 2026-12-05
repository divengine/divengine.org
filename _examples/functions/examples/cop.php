<?php
error_reporting(E_ALL & ~E_DEPRECATED); // Functions 1.0.1 on PHP 8.4+: see the notes
require __DIR__ . '/../vendor/autoload.php';

use function divengine\cop;

// cop() pours decoded JSON into typed objects: nested objects are built from
// the property types, and the items of an array from its @var docblock.
class Geo { public float $lat; public float $lng; }
class Address { public string $city; public Geo $geo; }
class Person
{
    public int $id;
    public string $name;
    /** @var array<\Address> */
    public array $addresses;
}

$json = '{"id": 7, "name": "Ada", "addresses": [
    {"city": "London", "geo": {"lat": 51.5, "lng": -0.12}},
    {"city": "Paris", "geo": {"lat": 48.85, "lng": 2.35}}]}';

$ada = new Person();
cop($ada, json_decode($json));

echo get_class($ada->addresses[1]), ' in ', $ada->addresses[1]->city, "\n";
echo get_class($ada->addresses[1]->geo), ' ', $ada->addresses[1]->geo->lat, "\n";

// Composing again changes only what the complement brings
cop($ada, ['name' => 'Ada Lovelace']);
echo "$ada->name, #$ada->id, ", count($ada->addresses), " addresses\n";
