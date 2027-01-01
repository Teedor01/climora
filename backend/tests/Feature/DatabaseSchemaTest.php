<?php

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Schema;
use Tests\TestCase;

class DatabaseSchemaTest extends TestCase
{
    use RefreshDatabase;

    public function test_all_specified_application_tables_exist(): void
    {
        $tables = [
            'users',
            'user_locations',
            'user_preferences',
            'weather_snapshots',
            'air_quality_snapshots',
            'daily_briefings',
            'alert_rules',
            'alert_states',
            'notifications',
            'push_registrations',
            'notification_deliveries',
        ];

        foreach ($tables as $table) {
            $this->assertTrue(Schema::hasTable($table), "Missing table: {$table}");
        }
    }

    public function test_alert_states_has_the_added_specification_columns(): void
    {
        $this->assertTrue(Schema::hasColumns('alert_states', [
            'forecast_start_at',
            'forecast_end_at',
            'advice_signature',
        ]));
    }

    public function test_issue_34_tables_have_their_specified_columns(): void
    {
        $expected = [
            'user_locations' => [
                'id', 'user_id', 'latitude', 'longitude', 'cell_lat', 'cell_lon',
                'place_name', 'timezone', 'source', 'consented_at',
                'created_at', 'updated_at',
            ],
            'weather_snapshots' => [
                'id', 'cell_lat', 'cell_lon', 'provider', 'observed_at', 'fetched_at',
                'temperature_c', 'apparent_temperature_c', 'relative_humidity_pct',
                'precipitation_mm', 'precipitation_probability_pct', 'wind_speed_kmh',
                'wind_gust_kmh', 'uv_index', 'weather_code', 'is_day', 'forecast',
                'created_at', 'updated_at',
            ],
            'air_quality_snapshots' => [
                'id', 'cell_lat', 'cell_lon', 'provider', 'model', 'grid_km',
                'observed_at', 'fetched_at', 'us_aqi', 'european_aqi',
                'pm2_5', 'pm10', 'ozone', 'created_at', 'updated_at',
            ],
            'daily_briefings' => [
                'id', 'user_id', 'local_date', 'weather_snapshot_id', 'status',
                'content', 'model_scores', 'model_version', 'generated_at',
                'created_at', 'updated_at',
            ],
            'notifications' => [
                'id', 'user_id', 'type', 'alert_rule_id', 'severity', 'title', 'body',
                'data', 'dedupe_key', 'phase', 'replace_tag', 'valid_from', 'valid_until',
                'superseded_at', 'suppressed_reason', 'read_at', 'created_at', 'updated_at',
            ],
            'push_registrations' => [
                'id', 'user_id', 'personal_access_token_id', 'registration_id',
                'registration_hash', 'platform', 'app_version', 'notifications_enabled',
                'is_active', 'last_registered_at', 'last_success_at', 'last_failure_at',
                'failure_count', 'created_at', 'updated_at',
            ],
            'notification_deliveries' => [
                'id', 'notification_id', 'push_registration_id', 'status', 'attempts',
                'last_error_code', 'accepted_at', 'created_at', 'updated_at',
            ],
        ];

        foreach ($expected as $table => $columns) {
            $this->assertTrue(
                Schema::hasColumns($table, $columns),
                "Missing columns on {$table}"
            );
        }
    }

    public function test_issue_34_indexes_use_explicit_names_with_expected_columns(): void
    {
        $expected = [
            'user_locations' => [
                'user_locations_user_id_unique' => [['user_id'], true],
                'user_locations_cell_index' => [['cell_lat', 'cell_lon'], false],
            ],
            'weather_snapshots' => [
                'weather_snapshots_cell_provider_observed_unique' => [
                    ['cell_lat', 'cell_lon', 'provider', 'observed_at'], true,
                ],
                'weather_snapshots_fetched_at_index' => [['fetched_at'], false],
            ],
            'air_quality_snapshots' => [
                'air_quality_snapshots_cell_provider_model_observed_unique' => [
                    ['cell_lat', 'cell_lon', 'provider', 'model', 'observed_at'], true,
                ],
                'air_quality_snapshots_fetched_at_index' => [['fetched_at'], false],
            ],
            'daily_briefings' => [
                'daily_briefings_user_local_date_unique' => [
                    ['user_id', 'local_date'], true,
                ],
            ],
            'notifications' => [
                'notifications_user_dedupe_key_unique' => [['user_id', 'dedupe_key'], true],
                'notifications_user_created_at_index' => [['user_id', 'created_at'], false],
                'notifications_user_read_at_index' => [['user_id', 'read_at'], false],
            ],
            'push_registrations' => [
                'push_registrations_personal_access_token_id_unique' => [
                    ['personal_access_token_id'], true,
                ],
                'push_registrations_registration_hash_unique' => [
                    ['registration_hash'], true,
                ],
                'push_registrations_user_active_index' => [
                    ['user_id', 'is_active'], false,
                ],
            ],
            'notification_deliveries' => [
                'notification_deliveries_notification_registration_unique' => [
                    ['notification_id', 'push_registration_id'], true,
                ],
                'notification_deliveries_status_updated_index' => [
                    ['status', 'updated_at'], false,
                ],
            ],
        ];

        foreach ($expected as $table => $indexes) {
            $actual = collect(Schema::getIndexes($table))->keyBy('name');

            foreach ($indexes as $name => [$columns, $unique]) {
                $this->assertLessThanOrEqual(
                    64,
                    strlen($name),
                    "Index name exceeds MySQL limit: {$name}"
                );
                $this->assertTrue($actual->has($name), "Missing index {$name} on {$table}");
                $this->assertSame(
                    $columns,
                    $actual[$name]['columns'],
                    "Unexpected columns for {$name}"
                );
                $this->assertSame(
                    $unique,
                    (bool) $actual[$name]['unique'],
                    "Unexpected uniqueness for {$name}"
                );
            }
        }
    }

    public function test_issue_34_foreign_keys_have_expected_delete_rules(): void
    {
        $expected = [
            'user_locations' => [
                ['user_id', 'users', 'cascade'],
            ],
            'daily_briefings' => [
                ['user_id', 'users', 'cascade'],
                ['weather_snapshot_id', 'weather_snapshots', 'set null'],
            ],
            'notifications' => [
                ['user_id', 'users', 'cascade'],
                ['alert_rule_id', 'alert_rules', 'set null'],
            ],
            'push_registrations' => [
                ['user_id', 'users', 'cascade'],
                ['personal_access_token_id', 'personal_access_tokens', 'cascade'],
            ],
            'notification_deliveries' => [
                ['notification_id', 'notifications', 'cascade'],
                ['push_registration_id', 'push_registrations', 'cascade'],
            ],
        ];

        foreach ($expected as $table => $foreignKeys) {
            $actual = collect(Schema::getForeignKeys($table));

            foreach ($foreignKeys as [$column, $foreignTable, $onDelete]) {
                $match = $actual->first(
                    fn (array $fk) => $fk['columns'] === [$column]
                        && $fk['foreign_table'] === $foreignTable
                        && str_replace('_', ' ', strtolower((string) $fk['on_delete'])) === $onDelete
                );

                $this->assertNotNull(
                    $match,
                    "Missing FK on {$table}.{$column} -> {$foreignTable} ({$onDelete})"
                );
            }
        }
    }
}
