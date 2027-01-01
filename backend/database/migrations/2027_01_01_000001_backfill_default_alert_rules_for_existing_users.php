<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\DB;

return new class extends Migration
{
    /**
     * Backfill the documented warning/critical defaults for existing accounts.
     *
     * The values mirror the assumptions in docs/02-architecture/backend-architecture.md.
     * Preventive info rules and humidity remain excluded while OD-36 is open.
     */
    public function up(): void
    {
        $rules = [
            ['condition_type' => 'heat', 'severity' => 'warning', 'threshold_value' => '35.0', 'clear_value' => '33.0'],
            ['condition_type' => 'heat', 'severity' => 'critical', 'threshold_value' => '40.0', 'clear_value' => '38.0'],
            ['condition_type' => 'uv', 'severity' => 'warning', 'threshold_value' => '8.0', 'clear_value' => '7.0'],
            ['condition_type' => 'uv', 'severity' => 'critical', 'threshold_value' => '11.0', 'clear_value' => '10.0'],
            ['condition_type' => 'rain', 'severity' => 'warning', 'threshold_value' => '10.0', 'clear_value' => '5.0'],
            ['condition_type' => 'rain', 'severity' => 'critical', 'threshold_value' => '30.0', 'clear_value' => '15.0'],
            ['condition_type' => 'strong_wind', 'severity' => 'warning', 'threshold_value' => '50.0', 'clear_value' => '40.0'],
            ['condition_type' => 'strong_wind', 'severity' => 'critical', 'threshold_value' => '70.0', 'clear_value' => '60.0'],
        ];

        DB::table('users')
            ->select('id')
            ->orderBy('id')
            ->chunkById(100, function ($users) use ($rules): void {
                $now = now();

                foreach ($users as $user) {
                    $rows = array_map(
                        fn (array $rule): array => [
                            ...$rule,
                            'user_id' => $user->id,
                            'enabled' => true,
                            'cooldown_minutes' => 180,
                            'created_at' => $now,
                            'updated_at' => $now,
                        ],
                        $rules,
                    );

                    // The unique key makes this safe for accounts that already have some rules.
                    DB::table('alert_rules')->insertOrIgnore($rows);
                }
            });
    }

    public function down(): void
    {
        // Intentionally retain user-owned rules; users may have customised them after migration.
    }
};
