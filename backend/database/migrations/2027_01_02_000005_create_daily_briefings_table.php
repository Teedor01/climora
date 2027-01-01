<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('daily_briefings', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->date('local_date');

            $table->foreignId('weather_snapshot_id')
                ->nullable()
                ->constrained('weather_snapshots')
                ->nullOnDelete();

            $table->string('status', 16);
            $table->json('content')->nullable();
            $table->json('model_scores')->nullable();
            $table->string('model_version', 64)->nullable();
            $table->dateTime('generated_at');

            $table->timestamps();

            $table->unique(
                ['user_id', 'local_date'],
                'daily_briefings_user_local_date_unique'
            );
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('daily_briefings');
    }
};
