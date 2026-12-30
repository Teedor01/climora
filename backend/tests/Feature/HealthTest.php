<?php

namespace Tests\Feature;

use App\Jobs\QueueHeartbeat;
use App\Support\HealthCheck;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Route;
use PHPUnit\Framework\Attributes\DataProvider;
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

    /**
     * Ages are in seconds, negative means dated in the future, null means never written.
     *
     * @return array<string, array{?int, ?int, list<string>}>
     */
    public static function heartbeatAges(): array
    {
        return [
            'both fresh' => [0, 0, []],
            'both at their limit' => [180, 900, []],
            'stale scheduler only' => [181, 0, ['scheduler']],
            'stale queue only' => [0, 901, ['queue']],
            'both stale' => [181, 901, ['scheduler', 'queue']],
            'missing scheduler only' => [null, 0, ['scheduler']],
            'missing queue only' => [0, null, ['queue']],
            'within clock skew' => [-30, -30, []],
            'future scheduler only' => [-31, 0, ['scheduler']],
            'future queue only' => [0, -31, ['queue']],
        ];
    }

    /**
     * @param  list<string>  $failed
     */
    #[DataProvider('heartbeatAges')]
    public function test_it_judges_each_heartbeat_on_its_own(?int $scheduler, ?int $queue, array $failed): void
    {
        config(['health.check_heartbeats' => true]);
        $this->freezeSecond();

        $beats = [HealthCheck::SCHEDULER_CACHE_KEY => $scheduler, HealthCheck::QUEUE_CACHE_KEY => $queue];

        foreach ($beats as $key => $age) {
            if ($age !== null) {
                Cache::forever($key, now()->getTimestamp() - $age);
            }
        }

        $this->assertSame($failed, app(HealthCheck::class)->failures());

        $this->get('/health')->assertStatus($failed === [] ? 200 : 503);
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
