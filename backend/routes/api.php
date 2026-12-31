<?php

use App\Http\Controllers\AppConfigController;
use App\Http\Controllers\Auth\ChangePasswordController;
use App\Http\Controllers\Auth\LoginController;
use App\Http\Controllers\Auth\LogoutController;
use App\Http\Controllers\Auth\RegistrationController;
use App\Http\Controllers\MeController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

Route::post('/auth/register', RegistrationController::class)
    ->middleware('throttle:5,1');

Route::post('/auth/login', LoginController::class)
    ->middleware('throttle:login');

Route::post('/auth/logout', LogoutController::class)
    ->middleware('auth:sanctum');

Route::post('/me/password', ChangePasswordController::class)
    ->middleware('auth:sanctum');

Route::get('/app-config', AppConfigController::class)
    ->middleware('throttle:app-config');

Route::get('/user', function (Request $request) {
    return $request->user();
})->middleware('auth:sanctum');

Route::get('/me', MeController::class)
    ->middleware('auth:sanctum');
