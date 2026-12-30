<?php

namespace Tests\Feature;

use App\Http\Controllers\HealthController;
use App\Jobs\QueueHeartbeat;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;
use RuntimeException;
use Tests\TestCase;

class HealthTest extends TestCase
{
    use RefreshDatabase;

    public function test_it_reports_ok_when_the_database_answers(): void
    {
        $this->get('/health')->assertOk()->assertExactJson(['status' => 'ok']);
    }

    public function test_it_reports_degraded_when_the_database_fails(): void
    {
        DB::shouldReceive('select')->once()->andThrow(new RuntimeException('down'));

        $this->get('/health')->assertStatus(503)->assertExactJson(['status' => 'degraded']);
    }

    public function test_it_requires_both_heartbeats_when_enabled(): void
    {
        config(['health.check_heartbeats' => true]);

        $this->get('/health')->assertStatus(503);

        Cache::forever(HealthController::SCHEDULER_CACHE_KEY, now()->getTimestamp());
        (new QueueHeartbeat)->handle();

        $this->get('/health')->assertOk();

        $this->travel(4)->minutes();

        $this->get('/health')->assertStatus(503);
    }
}
