<?php
// Shared by the examples: connects to PostgreSQL and makes the tables again.
// ORM reads inserted rows back with RETURNING, which PostgreSQL has.
require __DIR__ . '/vendor/autoload.php';

$pdo = new PDO('pgsql:dbname=divengine_orm_examples');
$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$pdo->exec(<<<SQL
    SET client_min_messages = warning;
    DROP SCHEMA IF EXISTS shop CASCADE;
    CREATE SCHEMA shop;
    CREATE TABLE shop.person (
        id serial PRIMARY KEY,
        first_name text NOT NULL,
        email text,
        created date NOT NULL DEFAULT '2026-01-01'
    );
    SQL);
divengine\orm::connectGlobal($pdo);
