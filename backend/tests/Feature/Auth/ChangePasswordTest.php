<?php

namespace Tests\Feature\Auth;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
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
            'Authorization' => 'Bearer ' . $currentToken->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'current-password-123',
            'password' => 'new-password-123',
            'password_confirmation' => 'new-password-123',
        ]);

        $response->assertOk()
            ->assertJsonPath(
                'data.message',
                'Password changed successfully.'
            );

        $user->refresh();

        $this->assertTrue(
            Hash::check('new-password-123', $user->password)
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
            'Authorization' => 'Bearer ' . $token->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'wrong-password',
            'password' => 'new-password-123',
            'password_confirmation' => 'new-password-123',
        ]);

        $response->assertUnprocessable()
            ->assertJsonValidationErrors('current_password');

        $this->assertTrue(
            Hash::check('current-password-123', $user->fresh()->password)
        );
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

        $response->assertUnauthorized();
    }

    public function test_password_change_requires_matching_confirmation(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);

        $token = $user->createToken('Current Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer ' . $token->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'current-password-123',
            'password' => 'new-password-123',
            'password_confirmation' => 'different-password-123',
        ]);

        $response->assertUnprocessable()
            ->assertJsonValidationErrors('password');
    }

    public function test_password_change_requires_at_least_ten_characters(): void
    {
        $user = User::factory()->create([
            'password' => 'current-password-123',
        ]);

        $token = $user->createToken('Current Android');

        $response = $this->withHeaders([
            'X-App-Version' => '0.1.0',
            'Authorization' => 'Bearer ' . $token->plainTextToken,
        ])->postJson('/api/v1/me/password', [
            'current_password' => 'current-password-123',
            'password' => 'short',
            'password_confirmation' => 'short',
        ]);

        $response->assertUnprocessable()
            ->assertJsonValidationErrors('password');
    }
}
