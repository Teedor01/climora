<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::table('users', function (Blueprint $table) {
            $table->string('name', 120)->change();
            $table->string('timezone', 64)->default('Africa/Lagos')->after('password');
            $table->timestamp('consented_at')->nullable()->after('timezone');
            $table->string('privacy_policy_version', 20)->nullable()->after('consented_at');
        });
    }

    public function down(): void
    {
        Schema::table('users', function (Blueprint $table) {
            $table->string('name', 255)->change();
            $table->dropColumn([
                'timezone',
                'consented_at',
                'privacy_policy_version',
            ]);
        });
    }
};
