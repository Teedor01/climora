	<?php

use App\Http\Controllers\AppConfigController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

Route::get('/app-config', AppConfigController::class)->middleware('throttle:app-config');

Route::get('/user', function (Request $request) {
    return $request->user();
})->middleware('auth:sanctum');
