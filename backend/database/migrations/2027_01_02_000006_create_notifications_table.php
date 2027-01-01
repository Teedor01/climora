<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('notifications', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->string('type', 24);

            $table->foreignId('alert_rule_id')
                ->nullable()
                ->constrained('alert_rules')
                ->nullOnDelete();

            $table->string('severity', 16);
            $table->string('title', 120);
            $table->string('body', 500);
            $table->json('data')->nullable();
            $table->string('dedupe_key', 120);
            $table->string('phase', 16)->nullable();
            $table->string('replace_tag', 80)->nullable();
            $table->dateTime('valid_from')->nullable();
            $table->dateTime('valid_until')->nullable();
            $table->dateTime('superseded_at')->nullable();
            $table->string('suppressed_reason', 32)->nullable();
            $table->dateTime('read_at')->nullable();

            $table->timestamps();

            $table->unique(
                ['user_id', 'dedupe_key'],
                'notifications_user_dedupe_key_unique'
            );
            $table->index(
                ['user_id', 'created_at'],
                'notifications_user_created_at_index'
            );
            $table->index(
                ['user_id', 'read_at'],
                'notifications_user_read_at_index'
            );
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('notifications');
    }
};
