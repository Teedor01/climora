<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('weather_snapshots', function (Blueprint $table) {
            $table->id();

            $table->decimal('cell_lat', 4, 1);
            $table->decimal('cell_lon', 4, 1);
            $table->string('provider', 32);

            $table->dateTime('observed_at');
            $table->dateTime('fetched_at');

            $table->decimal('temperature_c', 4, 1);
            $table->decimal('apparent_temperature_c', 4, 1)->nullable();
            $table->unsignedTinyInteger('relative_humidity_pct')->nullable();
            $table->decimal('precipitation_mm', 5, 1)->nullable();
            $table->unsignedTinyInteger('precipitation_probability_pct')->nullable();
            $table->decimal('wind_speed_kmh', 5, 1)->nullable();
            $table->decimal('wind_gust_kmh', 5, 1)->nullable();
            $table->decimal('uv_index', 3, 1)->nullable();
            $table->unsignedSmallInteger('weather_code')->nullable();
            $table->boolean('is_day')->nullable();
            $table->json('forecast')->nullable();

            $table->timestamps();

            $table->unique(
                ['cell_lat', 'cell_lon', 'provider', 'observed_at'],
                'weather_snapshots_cell_provider_observed_unique'
            );
            $table->index('fetched_at', 'weather_snapshots_fetched_at_index');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('weather_snapshots');
    }
};
