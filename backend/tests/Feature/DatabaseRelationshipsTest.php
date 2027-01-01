<?php

namespace Tests\Feature;

use App\Models\AirQualitySnapshot;
use App\Models\AlertState;
use App\Models\DailyBriefing;
use App\Models\Notification;
use App\Models\NotificationDelivery;
use App\Models\PushRegistration;
use App\Models\User;
use App\Models\UserLocation;
use App\Models\WeatherSnapshot;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Carbon;
use Tests\TestCase;

class DatabaseRelationshipsTest extends TestCase
{
    use RefreshDatabase;

    public function test_user_has_one_location_and_location_belongs_to_user(): void
    {
        $user = User::factory()->create();

        $location = $user->userLocation()->create($this->locationAttributes());

        $this->assertInstanceOf(UserLocation::class, $location);
        $this->assertSame($user->id, $location->user_id);
        $this->assertTrue($location->user->is($user));
        $this->assertTrue($user->userLocation->is($location));
    }

    public function test_weather_snapshot_has_many_daily_briefings(): void
    {
        $user = User::factory()->create();
        $snapshot = WeatherSnapshot::create($this->weatherAttributes());

        $briefing = $user->dailyBriefings()->create([
            'local_date' => '2027-01-02',
            'weather_snapshot_id' => $snapshot->id,
            'status' => 'complete',
            'generated_at' => now(),
        ]);

        $this->assertInstanceOf(DailyBriefing::class, $briefing);
        $this->assertTrue($briefing->user->is($user));
        $this->assertTrue($briefing->weatherSnapshot->is($snapshot));
        $this->assertTrue($snapshot->dailyBriefings->contains($briefing));
    }

    public function test_user_has_many_alert_rules_states_and_notifications(): void
    {
        $user = User::factory()->create();

        $rule = $user->alertRules()->create([
            'condition_type' => 'heat',
            'severity' => 'warning',
            'threshold_value' => 35.0,
            'clear_value' => 33.0,
        ]);

        $state = $rule->alertState()->create([
            'status' => 'active',
            'last_evaluated_at' => now(),
        ]);

        $notification = $user->inboxNotifications()->create([
            'type' => 'alert',
            'alert_rule_id' => $rule->id,
            'severity' => 'warning',
            'title' => 'Heat warning',
            'body' => 'High temperature expected.',
            'dedupe_key' => 'heat-warning-2027-01-02',
        ]);

        $this->assertInstanceOf(AlertState::class, $state);
        $this->assertTrue($state->alertRule->is($rule));
        $this->assertInstanceOf(Notification::class, $notification);
        $this->assertTrue($notification->user->is($user));
        $this->assertTrue($notification->alertRule->is($rule));
        $this->assertTrue($rule->notifications->contains($notification));
        $this->assertTrue($user->inboxNotifications->contains($notification));
    }

    public function test_user_has_many_push_registrations_and_deliveries(): void
    {
        $user = User::factory()->create();
        $token = $user->createToken('Test Android');
        $registration = $user->pushRegistrations()->create([
            ...$this->pushRegistrationAttributes(),
            'personal_access_token_id' => $token->accessToken->id,
        ]);

        $notification = $user->inboxNotifications()->create($this->notificationAttributes());

        $delivery = $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'pending',
        ]);

        $this->assertInstanceOf(PushRegistration::class, $registration);
        $this->assertTrue($registration->user->is($user));
        $this->assertTrue($registration->personalAccessToken->is($token->accessToken));
        $this->assertTrue($user->pushRegistrations->contains($registration));
        $this->assertInstanceOf(NotificationDelivery::class, $delivery);
        $this->assertTrue($delivery->notification->is($notification));
        $this->assertTrue($delivery->pushRegistration->is($registration));
        $this->assertTrue($notification->deliveries->contains($delivery));
        $this->assertTrue($registration->deliveries->contains($delivery));
    }

    public function test_alert_state_specification_columns_are_fillable_and_cast(): void
    {
        $user = User::factory()->create();
        $rule = $user->alertRules()->create([
            'condition_type' => 'heat',
            'severity' => 'warning',
            'threshold_value' => 35.0,
            'clear_value' => 33.0,
        ]);

        $state = $rule->alertState()->create([
            'status' => 'upcoming',
            'forecast_start_at' => '2027-01-02 12:00:00',
            'forecast_end_at' => '2027-01-02 16:00:00',
            'advice_signature' => 'heat-warning-v1',
            'last_evaluated_at' => now(),
        ])->fresh();

        $this->assertInstanceOf(Carbon::class, $state->forecast_start_at);
        $this->assertInstanceOf(Carbon::class, $state->forecast_end_at);
        $this->assertSame('2027-01-02 12:00:00', $state->forecast_start_at->format('Y-m-d H:i:s'));
        $this->assertSame('2027-01-02 16:00:00', $state->forecast_end_at->format('Y-m-d H:i:s'));
        $this->assertSame('heat-warning-v1', $state->advice_signature);
    }

    public function test_issue_34_models_cast_attributes(): void
    {
        $user = User::factory()->create();

        $location = $user->userLocation()->create($this->locationAttributes());
        $weather = WeatherSnapshot::create([
            ...$this->weatherAttributes(),
            'temperature_c' => 31.5,
            'apparent_temperature_c' => 34.2,
            'relative_humidity_pct' => 80,
            'is_day' => true,
            'forecast' => [['hour' => 1, 'temperature_c' => 31.5]],
        ]);
        $airQuality = AirQualitySnapshot::create([
            'cell_lat' => 6.5,
            'cell_lon' => 3.4,
            'provider' => 'open-meteo',
            'model' => 'cams_global',
            'grid_km' => 45,
            'observed_at' => now(),
            'fetched_at' => now(),
            'us_aqi' => 72,
            'european_aqi' => 41,
            'pm2_5' => 12.3,
            'pm10' => 24.6,
            'ozone' => 55.1,
        ]);
        $briefing = $user->dailyBriefings()->create([
            'local_date' => '2027-01-02',
            'status' => 'partial',
            'content' => [['type' => 'system', 'text' => 'Partial data']],
            'model_scores' => ['hydrate' => 0.8],
            'model_version' => '1.0.0',
            'generated_at' => now(),
        ]);
        $notification = $user->inboxNotifications()->create([
            ...$this->notificationAttributes(),
            'data' => ['target' => 'home', 'value' => 36.5],
            'read_at' => now(),
        ]);
        $token = $user->createToken('Test Android');
        $registration = $user->pushRegistrations()->create([
            ...$this->pushRegistrationAttributes(),
            'personal_access_token_id' => $token->accessToken->id,
            'notifications_enabled' => false,
            'is_active' => false,
            'failure_count' => 2,
            'last_success_at' => now(),
        ]);
        $delivery = $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'failed',
            'attempts' => 3,
            'accepted_at' => now(),
        ]);

        $this->assertSame('6.524', $location->latitude);
        $this->assertSame('3.379', $location->longitude);
        $this->assertSame('6.5', $location->cell_lat);
        $this->assertInstanceOf(Carbon::class, $location->consented_at);

        $this->assertSame('31.5', $weather->temperature_c);
        $this->assertSame('34.2', $weather->apparent_temperature_c);
        $this->assertIsInt($weather->relative_humidity_pct);
        $this->assertTrue($weather->is_day);
        $this->assertIsArray($weather->forecast);
        $this->assertInstanceOf(Carbon::class, $weather->observed_at);

        $this->assertIsInt($airQuality->grid_km);
        $this->assertIsInt($airQuality->us_aqi);
        $this->assertSame('12.3', $airQuality->pm2_5);
        $this->assertSame('55.1', $airQuality->ozone);

        $this->assertInstanceOf(Carbon::class, $briefing->local_date);
        $this->assertIsArray($briefing->content);
        $this->assertIsArray($briefing->model_scores);
        $this->assertInstanceOf(Carbon::class, $briefing->generated_at);

        $this->assertIsArray($notification->data);
        $this->assertInstanceOf(Carbon::class, $notification->read_at);

        $this->assertFalse($registration->notifications_enabled);
        $this->assertFalse($registration->is_active);
        $this->assertIsInt($registration->failure_count);
        $this->assertInstanceOf(Carbon::class, $registration->last_success_at);

        $this->assertIsInt($delivery->attempts);
        $this->assertInstanceOf(Carbon::class, $delivery->accepted_at);
    }

    public function test_user_id_cannot_be_mass_assigned_on_issue_34_child_models(): void
    {
        $user = User::factory()->create();

        $location = new UserLocation([
            'user_id' => $user->id,
            ...$this->locationAttributes(),
        ]);
        $briefing = new DailyBriefing([
            'user_id' => $user->id,
            'local_date' => '2027-01-02',
            'status' => 'complete',
            'generated_at' => now(),
        ]);
        $notification = new Notification([
            'user_id' => $user->id,
            ...$this->notificationAttributes(),
        ]);
        $registration = new PushRegistration([
            'user_id' => $user->id,
            ...$this->pushRegistrationAttributes(),
        ]);

        $this->assertNull($location->user_id);
        $this->assertNull($briefing->user_id);
        $this->assertNull($notification->user_id);
        $this->assertNull($registration->user_id);
    }

    public function test_issue_34_models_apply_specified_defaults(): void
    {
        $user = User::factory()->create();
        $token = $user->createToken('Test Android');
        $registration = $user->pushRegistrations()->create([
            ...$this->pushRegistrationAttributes(),
            'personal_access_token_id' => $token->accessToken->id,
        ])->fresh();

        $notification = $user->inboxNotifications()->create($this->notificationAttributes());
        $delivery = $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'pending',
        ])->fresh();

        $this->assertTrue($registration->notifications_enabled);
        $this->assertTrue($registration->is_active);
        $this->assertSame(0, $registration->failure_count);
        $this->assertSame(0, $delivery->attempts);
    }

    /**
     * @return array<string, mixed>
     */
    private function locationAttributes(): array
    {
        return [
            'latitude' => 6.524,
            'longitude' => 3.379,
            'cell_lat' => 6.5,
            'cell_lon' => 3.4,
            'place_name' => 'Lagos',
            'timezone' => 'Africa/Lagos',
            'source' => 'manual',
            'consented_at' => now(),
        ];
    }

    /**
     * @return array<string, mixed>
     */
    private function weatherAttributes(): array
    {
        return [
            'cell_lat' => 6.5,
            'cell_lon' => 3.4,
            'provider' => 'open-meteo',
            'observed_at' => now()->startOfHour(),
            'fetched_at' => now(),
            'temperature_c' => 30.0,
        ];
    }

    /**
     * @return array<string, mixed>
     */
    private function notificationAttributes(): array
    {
        return [
            'type' => 'system',
            'severity' => 'info',
            'title' => 'System notice',
            'body' => 'A system notice.',
            'dedupe_key' => 'system-2027-01-02',
        ];
    }

    /**
     * @return array<string, mixed>
     */
    private function pushRegistrationAttributes(): array
    {
        return [
            'registration_id' => 'fcm-registration-id',
            'registration_hash' => hash('sha256', 'fcm-registration-id'),
            'platform' => 'android',
            'app_version' => '0.1.0',
            'last_registered_at' => now(),
        ];
    }
}
