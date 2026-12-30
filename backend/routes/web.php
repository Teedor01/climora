<?php

use App\Http\Controllers\HealthController;
use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

// No web middleware: its database sessions would turn a database outage into a
// 500 before the check could report it.
Route::get('/health', HealthController::class)->withoutMiddleware('web');
