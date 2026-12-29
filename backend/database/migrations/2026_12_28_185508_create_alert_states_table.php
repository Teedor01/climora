<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('alert_states', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->foreignId('alert_rule_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->string('status', 16);

            $table->dateTime('episode_started_at')->nullable();
            $table->dateTime('last_evaluated_at');
            $table->decimal('last_value', 6, 1)->nullable();
            $table->dateTime('last_notified_at')->nullable();
            $table->dateTime('cooldown_until')->nullable();

            $table->timestamps();

            $table->unique(
                ['user_id', 'alert_rule_id'],
                'alert_states_user_rule_unique'
            );
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('alert_states');
    }
};
