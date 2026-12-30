<?php

namespace App\Jobs;

use App\Support\HealthCheck;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Queue\Queueable;

class QueueHeartbeat implements ShouldQueue
{
    use Queueable;

    public function handle(): void
    {
        HealthCheck::beat(HealthCheck::QUEUE_CACHE_KEY);
    }
}
