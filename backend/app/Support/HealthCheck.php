<?php

namespace App\Support;

use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;
use Throwable;

class HealthCheck
{
    public const SCHEDULER_CACHE_KEY = 'health:scheduler';

    public const QUEUE_CACHE_KEY = 'health:queue';

    public static function beat(string $key): void
    {
        Cache::forever($key, now()->getTimestamp());
    }

    /**
     * @return list<string> the names of the failed checks
     */
    public function failures(): array
    {
        try {
            DB::select('select 1');
        } catch (Throwable) {
            // Heartbeats live in the database cache, so there is nothing more to ask.
            return ['database'];
        }

        if (! config('health.check_heartbeats')) {
            return [];
        }

        $failed = [];

        if (! $this->isFresh(self::SCHEDULER_CACHE_KEY, config('health.scheduler_max_age'))) {
            $failed[] = 'scheduler';
        }

        if (! $this->isFresh(self::QUEUE_CACHE_KEY, config('health.queue_max_age'))) {
            $failed[] = 'queue';
        }

        return $failed;
    }

    private function isFresh(string $key, int $maxAge): bool
    {
        try {
            $beat = Cache::get($key);
        } catch (Throwable) {
            return false;
        }

        // Absolute age: a small clock correction is tolerated, but a timestamp
        // far in the future must not keep a dead process looking alive.
        return is_numeric($beat) && abs(now()->getTimestamp() - (int) $beat) <= $maxAge;
    }
}
