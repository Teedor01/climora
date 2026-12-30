<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        // Ensure (user_id, id) is a valid unique reference target.
        Schema::table('alert_rules', function (Blueprint $table) {
            $table->unique(
                ['user_id', 'id'],
                'alert_rules_user_id_id_unique'
            );
        });

        // Replace the independent alert_rule_id foreign key
        // with a composite ownership constraint.
        Schema::table('alert_states', function (Blueprint $table) {
            $table->dropForeign(['alert_rule_id']);

            $table->foreign(
                ['user_id', 'alert_rule_id'],
                'alert_states_user_rule_owner_foreign'
            )
                ->references(['user_id', 'id'])
                ->on('alert_rules')
                ->cascadeOnDelete();
        });
    }

    public function down(): void
    {
        // Restore the original independent foreign key.
        Schema::table('alert_states', function (Blueprint $table) {
            $table->dropForeign('alert_states_user_rule_owner_foreign');

            $table->foreign('alert_rule_id')
                ->references('id')
                ->on('alert_rules')
                ->cascadeOnDelete();
        });

        Schema::table('alert_rules', function (Blueprint $table) {
            $table->dropUnique('alert_rules_user_id_id_unique');
        });
    }
};
