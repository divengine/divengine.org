<?php
// A value can carry its own behavior and data: methods and a value of its
// own replace a switch over every case.
require __DIR__ . '/../vendor/autoload.php';

use divengine\enum;

abstract class Status extends enum
{
    abstract public function next(): Status;
    public function canEdit(): bool { return false; }
}

class Draft extends Status
{
    public $value = 'draft';
    public function next(): Status { return new Review(); }
    public function canEdit(): bool { return true; }
}

class Review extends Status
{
    public $value = 'in review';
    public function next(): Status { return new Published(); }
}

class Published extends Status
{
    public $value = 'published';
    public function next(): Status { return $this; }
}

$status = new Draft();
for ($i = 0; $i < 4; $i++) {
    printf("%-10s can edit: %s\n", $status, $status->canEdit() ? 'yes' : 'no');
    $status = $status->next();
}
