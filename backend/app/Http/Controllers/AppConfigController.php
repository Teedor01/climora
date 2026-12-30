<?php

namespace App\Http\Controllers;

use Illuminate\Http\JsonResponse;

class AppConfigController extends Controller
{
    public function __invoke(): JsonResponse
    {
        return response()->json([
            'data' => [
                'min_supported_version' => config('climora.min_supported_version'),
                'latest_version' => config('climora.latest_version'),
                'maintenance' => (bool) config('climora.maintenance'),
            ],
        ]);
    }
}
