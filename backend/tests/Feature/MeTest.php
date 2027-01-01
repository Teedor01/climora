<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Route;
use Monolog\Handler\TestHandler;
use RuntimeException;
use Tests\TestCase;

class MeTest extends TestCase
{
    use RefreshDatabase;

    public function test_authenticated_user_can_retrieve_their_profile(): void
    {
        $user = User::factory()->create([
            'name' => 'Test User',
            'email' => 'test@example.com',
            'timezone' => 'Africa/Lagos',
            'email_verified_at' => null,
        ]);

        $token = $user->createToken('Android')->plainTextToken;

        $response = $this->withToken($token)
            ->getJson('/api/v1/me');

        $response->assertOk()
            ->assertHeader('X-Request-ID')
            ->assertJsonPath('data.id', $user->id)
            ->assertJsonPath('data.name', 'Test User')
            ->assertJsonPath('data.email', 'test@example.com')
            ->assertJsonPath('data.timezone', 'Africa/Lagos')
            ->assertJsonPath('data.email_verified', false)
            ->assertJsonMissingPath('data.password')
            ->assertJsonMissingPath('data.remember_token')
            ->assertJsonMissingPath('data.consented_at')
            ->assertJsonMissingPath('data.privacy_policy_version')
            ->assertJsonMissingPath('data.email_verified_at')
            ->assertJsonMissingPath('data.created_at')
            ->assertJsonMissingPath('data.updated_at')
            ->assertJsonCount(5, 'data');

        $this->assertMatchesRegularExpression(
            '/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i',
            $response->headers->get('X-Request-ID')
        );
    }

    public function test_profile_endpoint_is_limited_to_sixty_requests_per_user_per_minute(): void
    {
        $token = User::factory()->create()->createToken('Android')->plainTextToken;

        for ($attempt = 1; $attempt <= 60; $attempt++) {
            $this->withToken($token)->getJson('/api/v1/me')->assertOk();
        }

        $response = $this->withToken($token)
            ->getJson('/api/v1/me');

        $response->assertTooManyRequests()
            ->assertJsonPath('error.code', 'rate_limited')
            ->assertJsonStructure([
                'error' => ['code', 'message', 'details', 'request_id'],
            ])
            ->assertHeader('X-Request-ID');

        $this->assertSame(
            $response->headers->get('X-Request-ID'),
            $response->json('error.request_id')
        );
    }

    public function test_profile_endpoint_requires_authentication(): void
    {
        $response = $this->getJson('/api/v1/me');

        $response->assertUnauthorized()
            ->assertJsonPath('error.code', 'unauthenticated')
            ->assertJsonStructure([
                'error' => ['code', 'message', 'details', 'request_id'],
            ])
            ->assertHeader('X-Request-ID');

        $this->assertSame(
            $response->headers->get('X-Request-ID'),
            $response->json('error.request_id')
        );
    }

    public function test_request_id_is_included_in_exception_log_context(): void
    {
        $originalDefault = config('logging.default');

        config([
            'logging.channels.request_id_test' => [
                'driver' => 'monolog',
                'handler' => TestHandler::class,
                'level' => 'debug',
            ],
        ]);

        Log::forgetChannel('request_id_test');
        Log::setDefaultDriver('request_id_test');

        try {
            Route::middleware('api')->get(
                '/api/v1/__request-id-log-test',
                function () {
                    throw new RuntimeException('Request ID logging test exception.');
                }
            );

            $response = $this->getJson('/api/v1/__request-id-log-test');

            $response->assertInternalServerError()
                ->assertJsonPath('error.code', 'server_error')
                ->assertHeader('X-Request-ID');

            $requestId = $response->headers->get('X-Request-ID');

            $this->assertSame(
                $requestId,
                $response->json('error.request_id')
            );

            $handler = Log::channel('request_id_test')
                ->getLogger()
                ->getHandlers()[0];

            $this->assertInstanceOf(TestHandler::class, $handler);

            $matchingRecord = null;

            foreach ($handler->getRecords() as $record) {
                if (($record['context']['request_id'] ?? null) === $requestId) {
                    $matchingRecord = $record;
                    break;
                }
            }

            $this->assertNotNull(
                $matchingRecord,
                'The exception log should contain the same request ID as the response.'
            );
        } finally {
            Log::setDefaultDriver($originalDefault);
            Log::forgetChannel('request_id_test');
        }
    }
}
