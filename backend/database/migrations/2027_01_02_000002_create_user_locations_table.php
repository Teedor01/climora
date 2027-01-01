<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('user_locations', function (Blueprint $table) {
            $table->id();

            $table->foreignId('user_id')
                ->unique()
                ->constrained()
                ->cascadeOnDelete();

            $table->decimal('latitude', 6, 3);
            $table->decimal('longitude', 6, 3);
            $table->decimal('cell_lat', 4, 1);
            $table->decimal('cell_lon', 4, 1);

            $table->string('place_name', 120)->nullable();
            $table->string('timezone', 64);
            $table->string('source', 16);
            $table->timestamp('consented_at')->nullable();

            $table->timestamps();

            $table->index(
                ['cell_lat', 'cell_lon'],
                'user_locations_cell_index'
            );
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('user_locations');
    }
};
