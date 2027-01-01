<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class ApiTokenTest extends TestCase
{
    use RefreshDatabase;

    public function test_api_routes_are_versioned_and_require_a_token(): void
    {
        $this->getJson('/api/v1/me')
            ->assertUnauthorized()
            ->assertJsonPath('error.code', 'unauthenticated');

        $this->getJson('/api/v1/user')
            ->assertNotFound()
            ->assertJsonPath('error.code', 'not_found')
            ->assertJsonStructure(['error' => ['code', 'message', 'details', 'request_id']]);
        $this->getJson('/api/user')->assertNotFound();
    }

    public function test_access_tokens_expire_after_90_days(): void
    {
        $token = User::factory()->create()->createToken('phone')->plainTextToken;

        $this->travel(89)->days();
        $this->withToken($token)->getJson('/api/v1/me')->assertOk();

        $this->app['auth']->forgetGuards();

        $this->travel(2)->days();
        $this->withToken($token)->getJson('/api/v1/me')
            ->assertUnauthorized()
            ->assertJsonPath('error.code', 'unauthenticated');
    }
}
