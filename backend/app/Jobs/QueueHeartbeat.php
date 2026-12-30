<?php

namespace App\Jobs;

use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Queue\Queueable;
use Illuminate\Support\Facades\Cache;

class QueueHeartbeat implements ShouldQueue
{
    use Queueable;

    public const CACHE_KEY = 'health:queue';

    public function handle(): void
    {
        Cache::forever(self::CACHE_KEY, now()->getTimestamp());
    }
}
