<?php

namespace Tests\Feature\Auth;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Log\Events\MessageLogged;
use Illuminate\Support\Facades\Event;
use Illuminate\Support\Facades\Hash;
use Tests\TestCase;

class LoginTest extends TestCase
{
    use RefreshDatabase;

    public function test_user_can_login_with_valid_credentials(): void
    {
        $user = User::factory()->create([
            'email' => 'login@example.com',
            'password' => 'secure-password-123',
        ]);

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/login', [
            'email' => 'login@example.com',
            'password' => 'secure-password-123',
            'device_name' => 'Test Android',
        ]);

        $response->assertOk()
            ->assertJsonStructure([
                'data' => [
                    'token',
                    'expires_at',
                    'user' => [
                        'id',
                        'name',
                        'email',
                        'email_verified',
                    ],
                ],
            ])
            ->assertJsonPath('data.user.id', $user->id)
            ->assertJsonPath('data.user.email', 'login@example.com');

        $this->assertDatabaseHas('personal_access_tokens', [
            'tokenable_id' => $user->id,
            'name' => 'Test Android',
        ]);
    }

    public function test_login_rejects_incorrect_password(): void
    {
        $user = User::factory()->create([
            'email' => 'login@example.com',
            'password' => 'secure-password-123',
        ]);

        $logs = [];
        Event::listen(MessageLogged::class, function (MessageLogged $event) use (&$logs): void {
            if ($event->message === 'auth.login.failed') {
                $logs[] = $event;
            }
        });

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/login', [
            'email' => 'login@example.com',
            'password' => 'wrong-password',
            'device_name' => 'Test Android',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonPath('error.details.email.0', 'The provided credentials are incorrect.')
            ->assertJsonStructure(['error' => ['code', 'message', 'details' => ['email'], 'request_id']]);

        $this->assertDatabaseCount('personal_access_tokens', 0);
        $this->assertCount(1, $logs);
        $this->assertSame('warning', $logs[0]->level);
        $this->assertSame($user->id, $logs[0]->context['user_id']);
        $this->assertIsString($logs[0]->context['request_id']);
    }

    public function test_login_rejects_unknown_email_with_the_same_generic_error(): void
    {
        config(['cache.default' => 'array']);

        $logs = [];
        Event::listen(MessageLogged::class, function (MessageLogged $event) use (&$logs): void {
            if ($event->message === 'auth.login.failed') {
                $logs[] = $event;
            }
        });

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/login', [
            'email' => 'unknown@example.com',
            'password' => 'wrong-password',
            'device_name' => 'Test Android',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonPath('error.details.email.0', 'The provided credentials are incorrect.')
            ->assertJsonStructure(['error' => ['code', 'message', 'details' => ['email'], 'request_id']]);

        $this->assertDatabaseCount('personal_access_tokens', 0);
        $this->assertCount(1, $logs);
        $this->assertSame('warning', $logs[0]->level);
        $this->assertNull($logs[0]->context['user_id']);
        $this->assertIsString($logs[0]->context['request_id']);
    }

    public function test_login_verifies_a_password_hash_for_unknown_email(): void
    {
        config(['cache.default' => 'array']);

        Hash::shouldReceive('make')
            ->once()
            ->andReturn('dummy-password-hash');
        Hash::shouldReceive('check')
            ->once()
            ->with('wrong-password', 'dummy-password-hash')
            ->andReturnFalse();

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/login', [
            'email' => 'unknown@example.com',
            'password' => 'wrong-password',
            'device_name' => 'Test Android',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.details.email.0', 'The provided credentials are incorrect.')
            ->assertJsonStructure(['error' => ['code', 'message', 'details' => ['email'], 'request_id']]);

        $this->assertDatabaseCount('personal_access_tokens', 0);
    }

    public function test_user_can_logout_and_current_token_is_revoked(): void
    {
        $user = User::factory()->create();

        $token = $user->createToken('Test Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer '.$token->plainTextToken,
        ])->postJson('/api/v1/auth/logout');

        $response->assertNoContent();

        $this->assertDatabaseMissing('personal_access_tokens', [
            'id' => $token->accessToken->id,
        ]);
    }

    public function test_login_rejects_array_email_with_validation_error_instead_of_server_error(): void
    {
        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/login', [
            'email' => ['x'],
            'password' => 'wrong-password',
            'device_name' => 'Test Android',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['code', 'message', 'details' => ['email'], 'request_id']]);
    }

    public function test_logout_is_limited_to_ten_requests_per_user_per_minute(): void
    {
        $user = User::factory()->create();

        for ($attempt = 1; $attempt <= 10; $attempt++) {
            $token = $user->createToken('Android '.$attempt)->plainTextToken;

            $this->withToken($token)
                ->postJson('/api/v1/auth/logout')
                ->assertNoContent();
        }

        $eleventhToken = $user->createToken('Android 11')->plainTextToken;

        $this->withToken($eleventhToken)
            ->postJson('/api/v1/auth/logout')
            ->assertTooManyRequests()
            ->assertJsonPath('error.code', 'rate_limited');
    }

    public function test_login_is_throttled_after_five_attempts(): void
    {
        for ($attempt = 1; $attempt <= 5; $attempt++) {
            $this->withHeaders([
                'X-App-Version' => '0.1.0',
            ])->postJson('/api/v1/auth/login', [
                'email' => 'throttle@example.com',
                'password' => 'wrong-password',
                'device_name' => 'Test Android',
            ])->assertUnprocessable();
        }

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/login', [
            'email' => 'throttle@example.com',
            'password' => 'wrong-password',
            'device_name' => 'Test Android',
        ]);

        $response->assertTooManyRequests()
            ->assertJsonPath('error.code', 'rate_limited')
            ->assertJsonStructure(['error' => ['code', 'message', 'details', 'request_id']]);
    }
}
