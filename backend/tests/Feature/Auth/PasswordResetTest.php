<?php

namespace Tests\Feature\Auth;

use App\Models\User;
use App\Notifications\ResetPasswordNotification;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\Notification;
use Illuminate\Support\Facades\Password;
use Tests\TestCase;

class PasswordResetTest extends TestCase
{
    use RefreshDatabase;

    public function test_forgot_password_returns_the_same_accepted_response_for_known_and_unknown_emails(): void
    {
        Notification::fake();

        $user = User::factory()->create();

        $knownResponse = $this->postJson('/api/v1/auth/forgot-password', [
            'email' => $user->email,
        ]);

        $unknownResponse = $this->postJson('/api/v1/auth/forgot-password', [
            'email' => 'unknown@example.com',
        ]);

        $knownResponse->assertAccepted();
        $unknownResponse->assertAccepted();

        $this->assertSame($knownResponse->json(), $unknownResponse->json());
        Notification::assertSentTo($user, ResetPasswordNotification::class);
    }

    public function test_forgot_password_queues_a_reset_email_for_existing_user(): void
    {
        Notification::fake();

        $user = User::factory()->create();

        $this->postJson('/api/v1/auth/forgot-password', [
            'email' => $user->email,
        ])->assertAccepted();

        Notification::assertSentTo($user, ResetPasswordNotification::class);
    }

    public function test_password_reset_changes_password_and_revokes_all_tokens(): void
    {
        $user = User::factory()->create([
            'password' => 'old-password-123',
        ]);

        $user->createToken('Android one');
        $user->createToken('Android two');

        $token = Password::createToken($user);

        $this->post('/password/reset', [
            'token' => $token,
            'email' => $user->email,
            'password' => 'new-password-123',
            'password_confirmation' => 'new-password-123',
        ])->assertRedirect(route('password.reset.complete'));

        $this->assertTrue(Hash::check('new-password-123', $user->fresh()->password));
        $this->assertDatabaseCount('personal_access_tokens', 0);
    }

    public function test_password_reset_form_has_restrictive_security_headers(): void
    {
        $this->get(route('password.reset', [
            'token' => 'example-token',
            'email' => 'user@example.com',
        ]))
            ->assertOk()
            ->assertHeader('X-Request-ID')
            ->assertHeader('X-Content-Type-Options', 'nosniff')
            ->assertHeader('X-Frame-Options', 'DENY')
            ->assertHeader('Referrer-Policy', 'no-referrer')
            ->assertHeader('Cache-Control', 'no-store, private');
    }
}
