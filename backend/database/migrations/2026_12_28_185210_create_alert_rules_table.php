<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('alert_rules', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->string('condition_type', 40);
            $table->string('severity', 16);

            $table->boolean('enabled')->default(true);

            $table->decimal('threshold_value', 6, 1);
            $table->decimal('clear_value', 6, 1);

            $table->unsignedSmallInteger('cooldown_minutes')->default(180);

            $table->timestamps();

            $table->unique(
                ['user_id', 'condition_type', 'severity'],
                'alert_rules_user_condition_severity_unique'
            );
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('alert_rules');
    }
};
