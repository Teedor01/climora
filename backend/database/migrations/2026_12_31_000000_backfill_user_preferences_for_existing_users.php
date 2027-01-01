<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\DB;

return new class extends Migration
{
    public function up(): void
    {
        DB::table('users')
            ->whereNotExists(function ($query) {
                $query->selectRaw('1')
                    ->from('user_preferences')
                    ->whereColumn('user_preferences.user_id', 'users.id');
            })
            ->orderBy('id')
            ->chunkById(100, function ($users): void {
                $now = now();
                $preferences = $users->map(fn ($user) => [
                    'user_id' => $user->id,
                    'temperature_unit' => 'c',
                    'wind_unit' => 'kmh',
                    'time_format' => '24h',
                    'push_enabled' => false,
                    'quiet_hours_enabled' => false,
                    'quiet_start' => null,
                    'quiet_end' => null,
                    'min_notify_severity' => 'info',
                    'air_quality_enabled' => false,
                    'created_at' => $now,
                    'updated_at' => $now,
                ])->all();

                if ($preferences !== []) {
                    DB::table('user_preferences')->insert($preferences);
                }
            });
    }

    public function down(): void
    {
        // Existing preference data is intentionally retained on rollback.
    }
};
