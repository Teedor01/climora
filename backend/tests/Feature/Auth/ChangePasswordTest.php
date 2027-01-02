<?php

namespace Tests\Feature\Auth;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Hash;
use Tests\TestCase;

class ChangePasswordTest extends TestCase
{
    use RefreshDatabase;

    public function test_user_can_change_password_and_other_tokens_are_revoked(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);

        $currentToken = $user->createToken('Current Android');
        $otherToken = $user->createToken('Other Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer '.$currentToken->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'current-password-123',
            'password' => 'new-password-123',
            'password_confirmation' => 'new-password-123',
        ]);

        $response->assertNoContent();

        $user->refresh();

        $this->assertTrue(
            Hash::check('new-password-123', $user->password)
        );

        $this->assertFalse(
            Hash::check('current-password-123', $user->password)
        );

        $this->assertDatabaseHas('personal_access_tokens', [
            'id' => $currentToken->accessToken->id,
        ]);

        $this->assertDatabaseMissing('personal_access_tokens', [
            'id' => $otherToken->accessToken->id,
        ]);
    }

    public function test_password_change_rejects_incorrect_current_password(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);

        $token = $user->createToken('Current Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer '.$token->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'wrong-password',
            'password' => 'new-password-123',
            'password_confirmation' => 'new-password-123',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['details' => ['current_password']]]);

        $this->assertTrue(
            Hash::check('current-password-123', $user->fresh()->password)
        );
    }

    public function test_password_change_is_limited_to_five_attempts_per_user_per_minute(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);
        $token = $user->createToken('Current Android')->plainTextToken;

        for ($attempt = 1; $attempt <= 5; $attempt++) {
            $this->withToken($token)
                ->postJson('/api/v1/me/password', [
                    'current_password' => 'wrong-password',
                    'password' => 'new-password-123',
                    'password_confirmation' => 'new-password-123',
                ])
                ->assertUnprocessable();
        }

        $this->withToken($token)
            ->postJson('/api/v1/me/password', [
                'current_password' => 'wrong-password',
                'password' => 'new-password-123',
                'password_confirmation' => 'new-password-123',
            ])
            ->assertTooManyRequests()
            ->assertJsonPath('error.code', 'rate_limited');
    }

    public function test_password_change_rate_limit_is_isolated_by_authenticated_user(): void
    {
        $firstUser = User::factory()->create([
            'password' => 'current-password-123',
        ]);
        $secondUser = User::factory()->create([
            'password' => 'current-password-123',
        ]);
        $firstToken = $firstUser->createToken('First Android')->plainTextToken;
        $secondToken = $secondUser->createToken('Second Android')->plainTextToken;

        for ($attempt = 1; $attempt <= 5; $attempt++) {
            $this->withToken($firstToken)
                ->postJson('/api/v1/me/password', [
                    'current_password' => 'wrong-password',
                    'password' => 'new-password-123',
                    'password_confirmation' => 'new-password-123',
                ])
                ->assertUnprocessable();
        }

        $this->withToken($firstToken)
            ->postJson('/api/v1/me/password', [
                'current_password' => 'wrong-password',
                'password' => 'new-password-123',
                'password_confirmation' => 'new-password-123',
            ])
            ->assertTooManyRequests()
            ->assertJsonPath('error.code', 'rate_limited');

        Auth::forgetGuards();

        $this->withToken($secondToken)
            ->postJson('/api/v1/me/password', [
                'current_password' => 'wrong-password',
                'password' => 'new-password-123',
                'password_confirmation' => 'new-password-123',
            ])
            ->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed');
    }

    public function test_password_change_requires_authentication(): void
    {
        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'current-password-123',
            'password' => 'new-password-123',
            'password_confirmation' => 'new-password-123',
        ]);

        $response->assertUnauthorized()
            ->assertJsonPath('error.code', 'unauthenticated')
            ->assertJsonStructure(['error' => ['code', 'message', 'details', 'request_id']]);
    }

    public function test_password_change_requires_matching_confirmation(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);

        $token = $user->createToken('Current Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer '.$token->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'current-password-123',
            'password' => 'new-password-123',
            'password_confirmation' => 'different-password-123',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['details' => ['password']]]);
    }

    public function test_password_change_rejects_passwords_longer_than_bcrypt_byte_limit(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);
        $token = $user->createToken('Current Android')->plainTextToken;
        $password = str_repeat('a', 73);

        $this->withToken($token)
            ->postJson('/api/v1/me/password', [
                'current_password' => 'current-password-123',
                'password' => $password,
                'password_confirmation' => $password,
            ])
            ->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['details' => ['password']]]);
    }

    public function test_password_change_requires_at_least_ten_characters(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);

        $token = $user->createToken('Current Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer '.$token->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'current-password-123',
            'password' => 'short',
            'password_confirmation' => 'short',
        ]);

        $response->assertUnprocessable()
            ->assertJsonPath('error.code', 'validation_failed')
            ->assertJsonStructure(['error' => ['details' => ['password']]]);
    }
}
