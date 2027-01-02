<?php

use App\Http\Controllers\AppConfigController;
use App\Http\Controllers\Auth\ChangePasswordController;
use App\Http\Controllers\Auth\ForgotPasswordController;
use App\Http\Controllers\Auth\LoginController;
use App\Http\Controllers\Auth\LogoutController;
use App\Http\Controllers\Auth\RegistrationController;
use App\Http\Controllers\Auth\ResendVerificationEmailController;
use App\Http\Controllers\MeController;
use Illuminate\Support\Facades\Route;

Route::post('/auth/register', RegistrationController::class)
    ->middleware('throttle:5,1');

Route::post('/auth/login', LoginController::class)
    ->middleware('throttle:login');

Route::post('/auth/forgot-password', ForgotPasswordController::class)
    ->middleware('throttle:5,1');

Route::post('/auth/logout', LogoutController::class)
    ->middleware(['auth:sanctum', 'throttle:logout']);

Route::post('/auth/email/resend', ResendVerificationEmailController::class)
    ->middleware(['auth:sanctum', 'throttle:verification-resend']);

Route::post('/me/password', ChangePasswordController::class)
    ->middleware(['auth:sanctum', 'throttle:password-change']);

Route::get('/app-config', AppConfigController::class)
    ->middleware('throttle:app-config');

Route::get('/me', MeController::class)
    ->middleware(['auth:sanctum', 'throttle:me']);
