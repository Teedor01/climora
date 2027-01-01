<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('alert_states', function (Blueprint $table) {
            $table->dateTime('forecast_start_at')->nullable()->after('status');
            $table->dateTime('forecast_end_at')->nullable()->after('forecast_start_at');
            $table->string('advice_signature', 120)->nullable()->after('forecast_end_at');
        });
    }

    public function down(): void
    {
        Schema::table('alert_states', function (Blueprint $table) {
            $table->dropColumn([
                'forecast_start_at',
                'forecast_end_at',
                'advice_signature',
            ]);
        });
    }
};
