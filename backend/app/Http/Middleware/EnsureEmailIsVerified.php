<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

class EnsureEmailIsVerified
{
    public function handle(Request $request, Closure $next): Response
    {
        if ($request->user()?->hasVerifiedEmail()) {
            return $next($request);
        }

        return response()->json([
            'error' => [
                'code' => 'email_unverified',
                'message' => 'Verify your email address to access this resource.',
                'details' => (object) [],
                'request_id' => $request->attributes->get('request_id'),
            ],
        ], 403)->header('X-Request-ID', $request->attributes->get('request_id'));
    }
}
