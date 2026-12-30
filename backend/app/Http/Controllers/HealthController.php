<?php

namespace App\Http\Controllers;

use App\Support\HealthCheck;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Log;

class HealthController extends Controller
{
    /**
     * The public response carries only the status. Failed checks go to the log.
     */
    public function __invoke(HealthCheck $health): JsonResponse
    {
        $failed = $health->failures();

        if ($failed !== []) {
            Log::warning('Health check degraded', ['failed' => $failed]);
        }

        return response()
            ->json(['status' => $failed === [] ? 'ok' : 'degraded'], $failed === [] ? 200 : 503)
            ->header('Cache-Control', 'no-store');
    }
}
