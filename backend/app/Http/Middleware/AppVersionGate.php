<?php

namespace App\Http\Middleware;

use Closure;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

class AppVersionGate
{
    public function handle(Request $request, Closure $next): Response
    {
        $appVersionHeader = $request->header('X-App-Version');

        // Unknown or missing version headers are treated as supported.
        if (! is_string($appVersionHeader)) {
            return $next($request);
        }

        // Expected format: 0.1.0 (1)
        if (! preg_match(
            '/^(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)\s+\((\d+)\)$/',
            trim($appVersionHeader),
            $matches
        )) {
            return $next($request);
        }

        $appVersion = $matches[1];
        $minimumVersion = config('climora.min_supported_version');

        if (
            is_string($minimumVersion) &&
            version_compare($appVersion, $minimumVersion, '<')
        ) {
            return response()->json([
                'error' => [
                    'code' => 'app_update_required',
                    'message' => 'Your Climora app version is no longer supported. Please update the app.',
                    'details' => [
                        'min_supported_version' => $minimumVersion,
                    ],
                    'request_id' => $request->attributes->get('request_id'),
                ],
            ], 426);
        }

        return $next($request);
    }
}
