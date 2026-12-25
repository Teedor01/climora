<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;

class DatabaseTest extends TestCase
{
    use RefreshDatabase;

    public function test_migrations_run_on_the_test_database(): void
    {
        $this->assertSame(config('database.default'), DB::connection()->getDriverName());

        $user = User::factory()->create();
        $user->createToken('ci');

        $this->assertDatabaseCount('users', 1);
        $this->assertDatabaseCount('personal_access_tokens', 1);
    }
}
