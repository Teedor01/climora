<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('push_registrations', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->foreignId('personal_access_token_id')
                ->unique()
                ->constrained('personal_access_tokens')
                ->cascadeOnDelete();

            $table->string('registration_id', 512);
            $table->char('registration_hash', 64)->unique();
            $table->string('platform', 16);
            $table->string('app_version', 32)->nullable();
            $table->boolean('notifications_enabled')->default(true);
            $table->boolean('is_active')->default(true);
            $table->dateTime('last_registered_at');
            $table->dateTime('last_success_at')->nullable();
            $table->dateTime('last_failure_at')->nullable();
            $table->unsignedTinyInteger('failure_count')->default(0);

            $table->timestamps();

            $table->index(
                ['user_id', 'is_active'],
                'push_registrations_user_active_index'
            );
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('push_registrations');
    }
};
