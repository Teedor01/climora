<?php

namespace Tests\Feature\Auth;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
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
        User::factory()->create([
            'email' => 'login@example.com',
            'password' => 'secure-password-123',
        ]);

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/login', [
            'email' => 'login@example.com',
            'password' => 'wrong-password',
            'device_name' => 'Test Android',
        ]);

        $response->assertUnprocessable()
            ->assertJsonValidationErrors('email');

        $this->assertDatabaseCount('personal_access_tokens', 0);
    }

    public function test_user_can_logout_and_current_token_is_revoked(): void
    {
        $user = User::factory()->create();

        $token = $user->createToken('Test Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer ' . $token->plainTextToken,
        ])->postJson('/api/v1/auth/logout');

        $response->assertOk()
            ->assertJsonPath(
                'data.message',
                'Successfully logged out.'
            );

        $this->assertDatabaseMissing('personal_access_tokens', [
            'id' => $token->accessToken->id,
        ]);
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

        $response->assertTooManyRequests();
    }
}
