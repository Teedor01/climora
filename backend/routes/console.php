<?php

use App\Http\Controllers\HealthController;
use App\Jobs\QueueHeartbeat;
use Illuminate\Foundation\Inspiring;
use Illuminate\Support\Facades\Artisan;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Schedule;

Artisan::command('inspire', function () {
    $this->comment(Inspiring::quote());
})->purpose('Display an inspiring quote');

Schedule::command('sanctum:prune-expired --hours=24')->daily();

// Proof that cron and a queue worker are alive, read by /health.
Schedule::call(fn () => Cache::forever(HealthController::SCHEDULER_CACHE_KEY, now()->getTimestamp()))
    ->everyMinute()
    ->name('health:scheduler-heartbeat');

Schedule::job(new QueueHeartbeat)->everyFiveMinutes();
