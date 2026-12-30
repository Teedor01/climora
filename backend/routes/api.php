<?php

use App\Http\Controllers\Auth\RegistrationController;
use App\Http\Controllers\AppConfigController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

Route::post('/auth/register', RegistrationController::class)
    ->middleware('throttle:5,1');

Route::get('/app-config', AppConfigController::class)->middleware('throttle:app-config');

Route::get('/user', function (Request $request) {
    return $request->user();
})->middleware('auth:sanctum');
