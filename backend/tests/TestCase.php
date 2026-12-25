<?php

namespace Tests;

use Illuminate\Foundation\Testing\TestCase as BaseTestCase;
use RuntimeException;

abstract class TestCase extends BaseTestCase
{
    /**
     * Runs before traits such as RefreshDatabase, which wipe the database.
     */
    protected function setUpTraits()
    {
        $connection = config('database.default');
        $database = config("database.connections.{$connection}.database");

        // Either SQLite in-memory (default) or a throwaway MySQL database ending in "_test".
        $disposable = ($connection === 'sqlite' && $database === ':memory:')
            || ($connection === 'mysql' && str_ends_with((string) $database, '_test'));

        if (! $disposable) {
            throw new RuntimeException("Refusing to run tests against [{$connection}: {$database}]. Expected SQLite in-memory or a MySQL *_test database.");
        }

        return parent::setUpTraits();
    }
}
