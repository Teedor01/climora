<?php

namespace App\Http\Controllers;

use App\Jobs\QueueHeartbeat;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use Throwable;

class HealthController extends Controller
{
    public const SCHEDULER_CACHE_KEY = 'health:scheduler';

    /**
     * The public response carries only the status. Failed checks go to the log.
     */
    public function __invoke(): JsonResponse
    {
        $failed = [];

        try {
            DB::select('select 1');
        } catch (Throwable) {
            $failed[] = 'database';
        }

        // Heartbeats live in the database cache, so skip them if it is down.
        if ($failed === [] && config('health.check_heartbeats')) {
            if (! $this->isFresh(self::SCHEDULER_CACHE_KEY, config('health.scheduler_max_age'))) {
                $failed[] = 'scheduler';
            }

            if (! $this->isFresh(QueueHeartbeat::CACHE_KEY, config('health.queue_max_age'))) {
                $failed[] = 'queue';
            }
        }

        if ($failed !== []) {
            Log::warning('Health check degraded', ['failed' => $failed]);
        }

        return response()
            ->json(['status' => $failed === [] ? 'ok' : 'degraded'], $failed === [] ? 200 : 503)
            ->header('Cache-Control', 'no-store');
    }

    private function isFresh(string $key, int $maxAge): bool
    {
        try {
            $beat = Cache::get($key);
        } catch (Throwable) {
            return false;
        }

        return is_numeric($beat) && now()->getTimestamp() - (int) $beat <= $maxAge;
    }
}
