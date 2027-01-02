<?php

namespace Tests;

use Illuminate\Foundation\Testing\TestCase as BaseTestCase;
use RuntimeException;

abstract class TestCase extends BaseTestCase
{
    protected function setUp(): void
    {
        parent::setUp();

        $this->withHeader('X-App-Version', '0.1.0 (1)');
    }

    /**
     * Runs before traits such as RefreshDatabase, which wipe the database.
     */
    protected function setUpTraits()
    {
        $connection = config('database.default');
        $settings = config("database.connections.{$connection}", []);
        $database = $settings['database'] ?? null;
        $host = $settings['host'] ?? null;

        // Either SQLite in-memory (default) or the local "climora_test" MySQL database.
        // A connection URL would override these settings, so it must be empty.
        $disposable = empty($settings['url']) && (
            ($connection === 'sqlite' && $database === ':memory:')
            || ($connection === 'mysql'
                && $database === 'climora_test'
                && in_array($host, ['127.0.0.1', 'localhost', '::1'], true))
        );

        if (! $disposable) {
            throw new RuntimeException("Refusing to run tests against [{$connection}: {$database}".($host ? " on {$host}" : '').']. Expected SQLite in-memory or the climora_test MySQL database on a local host, with no DB_URL.');
        }

        return parent::setUpTraits();
    }
}
