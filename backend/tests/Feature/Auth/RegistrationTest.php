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
            ->assertJsonValidationErrors('accept_privacy');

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
            ->assertJsonValidationErrors('email');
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
            ->assertJsonValidationErrors('password');

        $this->assertDatabaseMissing('users', [
            'email' => 'shortpassword@example.com',
        ]);
    }
}
