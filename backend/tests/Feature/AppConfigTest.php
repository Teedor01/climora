<?php

namespace Tests\Feature;

use Tests\TestCase;

class AppConfigTest extends TestCase
{
    public function test_app_config_returns_configured_values(): void
    {
        config([
            'climora.min_supported_version' => '0.1.0',
            'climora.latest_version' => '0.1.0',
            'climora.maintenance' => false,
        ]);

        $response = $this->getJson('/api/v1/app-config');

        $response->assertOk()
            ->assertJson([
                'data' => [
                    'min_supported_version' => '0.1.0',
                    'latest_version' => '0.1.0',
                    'maintenance' => false,
                ],
            ])
            ->assertHeader('X-Request-ID');

        $this->assertMatchesRegularExpression(
            '/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i',
            $response->headers->get('X-Request-ID')
        );
    }

    public function test_app_config_is_public_without_authentication(): void
    {
        $this->getJson('/api/v1/app-config')->assertOk();
    }

    public function test_supported_app_version_is_allowed(): void
    {
        $this->withHeaders([
            'X-App-Version' => '0.1.0 (1)',
        ])->getJson('/api/v1/app-config')->assertOk();
    }

    public function test_outdated_app_version_receives_426_response(): void
    {
        $clientRequestId = 'client-provided-request-id';

        $response = $this->withHeaders([
            'X-App-Version' => '0.0.9 (1)',
            'X-Request-ID' => $clientRequestId,
        ])->getJson('/api/v1/app-config');

        $response->assertStatus(426)
            ->assertJson([
                'error' => [
                    'code' => 'app_update_required',
                    'details' => [
                        'min_supported_version' => '0.1.0',
                    ],
                ],
            ])
            ->assertJsonStructure([
                'error' => ['code', 'message', 'details', 'request_id'],
            ])
            ->assertHeader('X-Request-ID');

        $requestId = $response->headers->get('X-Request-ID');

        $this->assertMatchesRegularExpression(
            '/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i',
            $requestId
        );

        $this->assertSame($requestId, $response->json('error.request_id'));
        $this->assertNotSame($clientRequestId, $requestId);
    }

    public function test_missing_app_version_header_is_allowed(): void
    {
        $this->getJson('/api/v1/app-config')->assertOk();
    }

    public function test_unrecognised_app_version_header_is_allowed(): void
    {
        $this->withHeaders([
            'X-App-Version' => 'invalid-version',
        ])->getJson('/api/v1/app-config')->assertOk();
    }

    public function test_app_config_is_rate_limited_to_30_requests_per_minute(): void
    {
        for ($i = 0; $i < 30; $i++) {
            $this->getJson('/api/v1/app-config')->assertOk();
        }

        $this->getJson('/api/v1/app-config')
            ->assertStatus(429)
            ->assertJsonPath('error.code', 'rate_limited')
            ->assertJsonStructure(['error' => ['code', 'message', 'details', 'request_id']]);
    }
}
