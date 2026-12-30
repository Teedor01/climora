<?php

namespace Tests\Feature;

use App\Jobs\QueueHeartbeat;
use App\Support\HealthCheck;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Route;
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

        HealthCheck::beat(HealthCheck::SCHEDULER_CACHE_KEY);
        (new QueueHeartbeat)->handle();

        $this->get('/health')->assertOk();

        $this->travel(4)->minutes();

        $this->get('/health')->assertStatus(503);
    }

    public function test_it_rejects_heartbeats_dated_far_in_the_future(): void
    {
        config(['health.check_heartbeats' => true]);

        $this->travel(1)->hours();
        HealthCheck::beat(HealthCheck::SCHEDULER_CACHE_KEY);
        HealthCheck::beat(HealthCheck::QUEUE_CACHE_KEY);
        $this->travelBack();

        $this->get('/health')->assertStatus(503);
    }

    public function test_it_runs_without_any_route_middleware(): void
    {
        $route = Route::getRoutes()->match(request()->create('/health'));

        $this->assertSame([], app('router')->gatherRouteMiddleware($route));
    }

    public function test_the_scheduler_and_queue_write_the_heartbeats(): void
    {
        config(['health.check_heartbeats' => true]);

        // The test queue is synchronous, so the queued job runs inside this call.
        $this->travelTo(now()->startOfHour());
        $this->artisan('schedule:run')->assertSuccessful();

        $this->get('/health')->assertOk();
    }
}
