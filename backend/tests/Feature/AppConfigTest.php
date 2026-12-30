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

        $this->getJson('/api/v1/app-config')
            ->assertOk()
            ->assertJson([
                'data' => [
                    'min_supported_version' => '0.1.0',
                    'latest_version' => '0.1.0',
                    'maintenance' => false,
                ],
            ]);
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
        $this->withHeaders([
            'X-App-Version' => '0.0.9 (1)',
        ])->getJson('/api/v1/app-config')
            ->assertStatus(426)
            ->assertJson([
                'error' => [
                    'code' => 'app_update_required',
                    'details' => [
                        'min_supported_version' => '0.1.0',
                    ],
                ],
            ]);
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
            ->assertStatus(429);
    }
}
