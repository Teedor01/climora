<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('notification_deliveries', function (Blueprint $table) {
            $table->id();

            $table->foreignId('notification_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->foreignId('push_registration_id')
                ->constrained()
                ->cascadeOnDelete();

            $table->string('status', 16);
            $table->unsignedTinyInteger('attempts')->default(0);
            $table->string('last_error_code', 60)->nullable();
            $table->dateTime('accepted_at')->nullable();

            $table->timestamps();

            $table->unique(
                ['notification_id', 'push_registration_id'],
                'notification_deliveries_notification_registration_unique'
            );
            $table->index(
                ['status', 'updated_at'],
                'notification_deliveries_status_updated_index'
            );
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('notification_deliveries');
    }
};
