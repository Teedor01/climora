<?php

use App\Http\Controllers\Auth\ResetPasswordController;
use App\Http\Controllers\Auth\ShowResetPasswordController;
use App\Http\Controllers\Auth\VerifyEmailController;
use App\Http\Controllers\HealthController;
use App\Http\Middleware\RequestId;
use App\Http\Middleware\UtilityPageSecurityHeaders;
use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

Route::middleware([RequestId::class, UtilityPageSecurityHeaders::class])->group(function () {
    Route::get('/email/verify/{id}/{hash}', VerifyEmailController::class)
        ->middleware(['signed', 'throttle:6,1'])
        ->name('verification.verify');

    Route::get('/password/reset/complete', function () {
        return response()->view('auth.reset-password-complete')
            ->header('Cache-Control', 'no-store, private');
    })->name('password.reset.complete');

    Route::get('/password/reset/{token}', ShowResetPasswordController::class)
        ->middleware('throttle:10,1')
        ->name('password.reset');

    Route::post('/password/reset', ResetPasswordController::class)
        ->middleware('throttle:5,1')
        ->name('password.reset.submit');
});

// No web middleware: its database sessions would turn a database outage into a
// 500 before the check could report it.
Route::get('/health', HealthController::class)->withoutMiddleware('web');
