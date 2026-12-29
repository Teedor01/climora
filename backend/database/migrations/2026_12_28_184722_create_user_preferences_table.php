<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('user_preferences', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')
                ->unique()
                ->constrained()
                ->cascadeOnDelete();

            $table->string('temperature_unit', 8)->default('c');
            $table->string('wind_unit', 8)->default('kmh');
            $table->string('time_format', 8)->default('24h');

            $table->boolean('push_enabled')->default(false);

            $table->boolean('quiet_hours_enabled')->default(false);
            $table->time('quiet_start')->nullable();
            $table->time('quiet_end')->nullable();

            $table->string('min_notify_severity', 16)->default('warning');

            $table->boolean('air_quality_enabled')->default(false);

            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('user_preferences');
    }
};
