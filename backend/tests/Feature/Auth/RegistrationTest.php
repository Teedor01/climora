<?php

namespace Tests\Feature\Auth;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class RegistrationTest extends TestCase
{
    use RefreshDatabase;

    public function test_user_can_register_with_valid_details(): void
    {
        config(['climora.privacy_policy_version' => '1.0']);

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/register', [
            'name' => 'Test User',
            'email' => 'newuser@example.com',
            'password' => 'secure-password-123',
            'password_confirmation' => 'secure-password-123',
            'accept_privacy' => true,
            'device_name' => 'Test iPhone',
        ]);

        $response->assertCreated()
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
            ->assertJsonPath('data.user.name', 'Test User')
            ->assertJsonPath('data.user.email', 'newuser@example.com')
            ->assertJsonPath('data.user.email_verified', false);

        $this->assertDatabaseHas('users', [
            'email' => 'newuser@example.com',
        ]);

        $user = User::where('email', 'newuser@example.com')->firstOrFail();

        $this->assertNotNull($user->consented_at);
        $this->assertSame('1.0', $user->privacy_policy_version);
        $this->assertDatabaseHas('user_preferences', [
            'user_id' => $user->id,
            'temperature_unit' => 'c',
            'wind_unit' => 'kmh',
            'time_format' => '24h',
            'push_enabled' => false,
            'min_notify_severity' => 'info',
            'air_quality_enabled' => false,
        ]);
        $this->assertDatabaseHas('personal_access_tokens', [
            'tokenable_id' => $user->id,
            'name' => 'Test iPhone',
        ]);
    }

    public function test_registration_requires_privacy_acceptance(): void
    {
        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/register', [
            'name' => 'Test User',
            'email' => 'privacy@example.com',
            'password' => 'secure-password-123',
            'password_confirmation' => 'secure-password-123',
            'accept_privacy' => false,
            'device_name' => 'Test iPhone',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['code', 'message', 'details' => ['accept_privacy'], 'request_id']]);

        $this->assertDatabaseMissing('users', [
            'email' => 'privacy@example.com',
        ]);
    }

    public function test_registration_rejects_duplicate_email(): void
    {
        User::factory()->create([
            'email' => 'existing@example.com',
        ]);

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/register', [
            'name' => 'Another User',
            'email' => 'existing@example.com',
            'password' => 'secure-password-123',
            'password_confirmation' => 'secure-password-123',
            'accept_privacy' => true,
            'device_name' => 'Test iPhone',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['details' => ['email']]]);
    }

    public function test_registration_rejects_passwords_longer_than_bcrypt_byte_limit(): void
    {
        $password = str_repeat('a', 73);

        $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/register', [
            'name' => 'Test User',
            'email' => 'longpassword@example.com',
            'password' => $password,
            'password_confirmation' => $password,
            'accept_privacy' => true,
            'device_name' => 'Test Android',
        ])->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['details' => ['password']]]);
    }

    public function test_registration_rejects_password_shorter_than_ten_characters(): void
    {
        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/auth/register', [
            'name' => 'Test User',
            'email' => 'shortpassword@example.com',
            'password' => 'short123',
            'password_confirmation' => 'short123',
            'accept_privacy' => true,
            'device_name' => 'Test iPhone',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['details' => ['password']]]);

        $this->assertDatabaseMissing('users', [
            'email' => 'shortpassword@example.com',
        ]);
    }
}
