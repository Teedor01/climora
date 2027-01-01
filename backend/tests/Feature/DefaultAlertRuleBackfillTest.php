<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class DefaultAlertRuleBackfillTest extends TestCase
{
    use RefreshDatabase;

    public function test_backfill_adds_missing_rules_without_overwriting_custom_rules_and_is_repeatable(): void
    {
        $user = User::factory()->create();

        $user->alertRules()->create([
            'condition_type' => 'heat',
            'severity' => 'warning',
            'enabled' => true,
            'threshold_value' => 34.0,
            'clear_value' => 32.0,
            'cooldown_minutes' => 240,
        ]);

        $migration = require database_path(
            'migrations/2027_01_01_000001_backfill_default_alert_rules_for_existing_users.php'
        );

        $migration->up();
        $migration->up();

        $this->assertDatabaseCount('alert_rules', 8);
        $this->assertDatabaseHas('alert_rules', [
            'user_id' => $user->id,
            'condition_type' => 'heat',
            'severity' => 'warning',
            'threshold_value' => 34.0,
            'clear_value' => 32.0,
            'cooldown_minutes' => 240,
        ]);

        $migration->down();

        $this->assertDatabaseCount('alert_rules', 8);
    }
}
