<?php

namespace Tests\Feature\Auth;

use App\Models\User;
use App\Notifications\VerifyEmailNotification;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Notification;
use Illuminate\Support\Facades\Route;
use Illuminate\Support\Facades\URL;
use Tests\TestCase;

class EmailVerificationTest extends TestCase
{
    use RefreshDatabase;

    public function test_signed_verification_link_marks_the_email_as_verified(): void
    {
        $user = User::factory()->create([
            'email_verified_at' => null,
        ]);

        $url = URL::temporarySignedRoute(
            'verification.verify',
            now()->addMinutes(60),
            [
                'id' => $user->id,
                'hash' => sha1($user->getEmailForVerification()),
            ],
        );

        $this->get($url)
            ->assertOk()
            ->assertSee('Email verified')
            ->assertHeader('X-Request-ID')
            ->assertHeader('X-Content-Type-Options', 'nosniff')
            ->assertHeader('X-Frame-Options', 'DENY')
            ->assertHeader('Referrer-Policy', 'no-referrer')
            ->assertHeader('Cache-Control', 'no-store, private');

        $this->assertNotNull($user->fresh()->email_verified_at);
    }

    public function test_expired_or_modified_verification_link_is_rejected(): void
    {
        $user = User::factory()->create([
            'email_verified_at' => null,
        ]);

        $url = URL::temporarySignedRoute(
            'verification.verify',
            now()->subMinute(),
            [
                'id' => $user->id,
                'hash' => sha1($user->getEmailForVerification()),
            ],
        );

        $this->get($url)->assertForbidden();
        $this->assertNull($user->fresh()->email_verified_at);
    }

    public function test_unverified_user_can_resend_verification_email(): void
    {
        Notification::fake();

        $user = User::factory()->create([
            'email_verified_at' => null,
        ]);

        $token = $user->createToken('Android')->plainTextToken;

        $this->withToken($token)
            ->postJson('/api/v1/auth/email/resend')
            ->assertAccepted();

        Notification::assertSentTo($user, VerifyEmailNotification::class);
    }

    public function test_verified_user_does_not_receive_another_verification_email(): void
    {
        Notification::fake();

        $user = User::factory()->create([
            'email_verified_at' => now(),
        ]);

        $this->withToken($user->createToken('Android')->plainTextToken)
            ->postJson('/api/v1/auth/email/resend')
            ->assertAccepted();

        Notification::assertNothingSent();
    }

    public function test_unverified_user_is_blocked_from_verified_data_routes(): void
    {
        $user = User::factory()->create([
            'email_verified_at' => null,
        ]);

        Route::middleware(['api', 'auth:sanctum', 'verified.api'])
            ->get('/api/v1/__verified-test', fn () => response()->json(['data' => 'secret']));

        $this->withToken($user->createToken('Android')->plainTextToken)
            ->getJson('/api/v1/__verified-test')
            ->assertForbidden()
            ->assertJsonPath('error.code', 'email_unverified');
    }

    public function test_verified_user_can_access_verified_data_routes(): void
    {
        $user = User::factory()->create([
            'email_verified_at' => now(),
        ]);

        Route::middleware(['api', 'auth:sanctum', 'verified.api'])
            ->get('/api/v1/__verified-test', fn () => response()->json(['data' => 'secret']));

        $this->withToken($user->createToken('Android')->plainTextToken)
            ->getJson('/api/v1/__verified-test')
            ->assertOk()
            ->assertJsonPath('data', 'secret');
    }

    public function test_verification_resend_is_limited_to_three_requests_per_hour(): void
    {
        Notification::fake();

        $user = User::factory()->unverified()->create();
        $token = $user->createToken('Android')->plainTextToken;

        for ($attempt = 0; $attempt < 3; $attempt++) {
            $this->withToken($token)
                ->postJson('/api/v1/auth/email/resend')
                ->assertAccepted();
        }

        $this->withToken($token)
            ->postJson('/api/v1/auth/email/resend')
            ->assertTooManyRequests()
            ->assertJsonPath('error.code', 'rate_limited');
    }
}
