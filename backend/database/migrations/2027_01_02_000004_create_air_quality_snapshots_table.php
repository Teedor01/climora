<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('air_quality_snapshots', function (Blueprint $table) {
            $table->id();

            $table->decimal('cell_lat', 4, 1);
            $table->decimal('cell_lon', 4, 1);
            $table->string('provider', 32);
            $table->string('model', 32);
            $table->unsignedSmallInteger('grid_km')->nullable();

            $table->dateTime('observed_at');
            $table->dateTime('fetched_at');

            $table->unsignedSmallInteger('us_aqi')->nullable();
            $table->unsignedSmallInteger('european_aqi')->nullable();
            $table->decimal('pm2_5', 6, 1)->nullable();
            $table->decimal('pm10', 6, 1)->nullable();
            $table->decimal('ozone', 6, 1)->nullable();

            $table->timestamps();

            $table->unique(
                ['cell_lat', 'cell_lon', 'provider', 'model', 'observed_at'],
                'air_quality_snapshots_cell_provider_model_observed_unique'
            );
            $table->index('fetched_at', 'air_quality_snapshots_fetched_at_index');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('air_quality_snapshots');
    }
};
