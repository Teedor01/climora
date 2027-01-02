<?php

namespace App\Providers;

use Illuminate\Cache\RateLimiting\Limit;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    public function register(): void
    {
        //
    }

    public function boot(): void
    {
        RateLimiter::for('app-config', function (Request $request) {
            return Limit::perMinute(30)->by($request->ip());
        });

        RateLimiter::for('login', function (Request $request) {
            $email = $request->input('email');
            $emailKey = is_string($email) ? mb_strtolower($email) : 'invalid';

            return [
                Limit::perMinute(5)->by(
                    'login-email:'.$emailKey.':'.$request->ip()
                ),
                Limit::perMinute(5)->by(
                    'login-ip:'.$request->ip()
                ),
            ];
        });

        RateLimiter::for('verification-resend', function (Request $request) {
            return Limit::perHour(3)->by(
                'verification-resend-user:'.$request->user()->getAuthIdentifier()
            );
        });

        RateLimiter::for('password-change', function (Request $request) {
            return Limit::perMinute(5)->by(
                'password-change-user:'.$request->user()->getAuthIdentifier()
            );
        });

        RateLimiter::for('logout', function (Request $request) {
            return Limit::perMinute(10)->by(
                'logout-user:'.$request->user()->getAuthIdentifier()
            );
        });

        RateLimiter::for('me', function (Request $request) {
            return Limit::perMinute(60)->by(
                'me-user:'.$request->user()->getAuthIdentifier()
            );
        });
    }
}
