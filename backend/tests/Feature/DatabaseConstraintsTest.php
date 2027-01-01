<?php

namespace Tests\Feature;

use App\Models\AirQualitySnapshot;
use App\Models\Notification;
use App\Models\PushRegistration;
use App\Models\User;
use App\Models\WeatherSnapshot;
use Illuminate\Database\QueryException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class DatabaseConstraintsTest extends TestCase
{
    use RefreshDatabase;

    public function test_user_can_have_only_one_location(): void
    {
        $user = User::factory()->create();
        $user->userLocation()->create($this->locationAttributes());

        $this->expectException(QueryException::class);

        $user->userLocation()->create([
            ...$this->locationAttributes(),
            'place_name' => 'Another place',
        ]);
    }

    public function test_weather_snapshot_unique_key_prevents_duplicate_observations(): void
    {
        $attributes = $this->weatherAttributes();
        WeatherSnapshot::create($attributes);

        $this->assertSame(1, WeatherSnapshot::count());

        try {
            WeatherSnapshot::create($attributes);
            $this->fail('Expected duplicate weather snapshot to be rejected.');
        } catch (QueryException) {
            // Expected.
        }

        WeatherSnapshot::create([
            ...$attributes,
            'observed_at' => now()->addHour(),
        ]);
        WeatherSnapshot::create([
            ...$attributes,
            'provider' => 'other-provider',
        ]);

        $this->assertSame(3, WeatherSnapshot::count());
    }

    public function test_air_quality_unique_key_includes_model(): void
    {
        $attributes = $this->airQualityAttributes();
        AirQualitySnapshot::create($attributes);

        try {
            AirQualitySnapshot::create($attributes);
            $this->fail('Expected duplicate air quality snapshot to be rejected.');
        } catch (QueryException) {
            // Expected.
        }

        AirQualitySnapshot::create([
            ...$attributes,
            'model' => 'cams_europe',
        ]);

        $this->assertSame(2, AirQualitySnapshot::count());
    }

    public function test_user_can_have_only_one_briefing_per_local_date(): void
    {
        $user = User::factory()->create();
        $user->dailyBriefings()->create([
            'local_date' => '2027-01-02',
            'status' => 'complete',
            'generated_at' => now(),
        ]);

        try {
            $user->dailyBriefings()->create([
                'local_date' => '2027-01-02',
                'status' => 'partial',
                'generated_at' => now(),
            ]);
            $this->fail('Expected duplicate briefing date to be rejected.');
        } catch (QueryException) {
            // Expected.
        }

        $user->dailyBriefings()->create([
            'local_date' => '2027-01-03',
            'status' => 'complete',
            'generated_at' => now(),
        ]);

        $this->assertSame(2, $user->dailyBriefings()->count());
    }

    public function test_notification_dedupe_key_is_unique_per_user(): void
    {
        $user = User::factory()->create();
        $anotherUser = User::factory()->create();

        $user->inboxNotifications()->create($this->notificationAttributes());

        try {
            $user->inboxNotifications()->create($this->notificationAttributes());
            $this->fail('Expected duplicate notification to be rejected.');
        } catch (QueryException) {
            // Expected.
        }

        $anotherUser->inboxNotifications()->create($this->notificationAttributes());

        $this->assertSame(2, Notification::count());
    }

    public function test_push_registration_hash_and_token_are_unique(): void
    {
        $user = User::factory()->create();
        $token = $user->createToken('First Android');
        $secondToken = $user->createToken('Second Android');

        $user->pushRegistrations()->create([
            ...$this->pushRegistrationAttributes(),
            'personal_access_token_id' => $token->accessToken->id,
        ]);

        try {
            $user->pushRegistrations()->create([
                ...$this->pushRegistrationAttributes(),
                'personal_access_token_id' => $secondToken->accessToken->id,
            ]);
            $this->fail('Expected duplicate registration hash to be rejected.');
        } catch (QueryException) {
            // Expected.
        }

        try {
            $user->pushRegistrations()->create([
                'registration_id' => 'another-id',
                'registration_hash' => hash('sha256', 'another-id'),
                'platform' => 'android',
                'last_registered_at' => now(),
                'personal_access_token_id' => $token->accessToken->id,
            ]);
            $this->fail('Expected duplicate personal access token to be rejected.');
        } catch (QueryException) {
            // Expected.
        }

        $this->assertSame(1, PushRegistration::count());
    }

    public function test_notification_delivery_pair_is_unique(): void
    {
        $user = User::factory()->create();
        $notification = $user->inboxNotifications()->create($this->notificationAttributes());
        $registration = $this->createPushRegistration($user);

        $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'pending',
        ]);

        $this->expectException(QueryException::class);

        $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'accepted',
        ]);
    }

    public function test_deleting_weather_snapshot_sets_briefing_reference_to_null(): void
    {
        $user = User::factory()->create();
        $snapshot = WeatherSnapshot::create($this->weatherAttributes());
        $briefing = $user->dailyBriefings()->create([
            'local_date' => '2027-01-02',
            'weather_snapshot_id' => $snapshot->id,
            'status' => 'complete',
            'generated_at' => now(),
        ]);

        $snapshot->delete();

        $this->assertDatabaseHas('daily_briefings', [
            'id' => $briefing->id,
            'weather_snapshot_id' => null,
        ]);
    }

    public function test_deleting_alert_rule_sets_notification_reference_to_null_and_cascades_state(): void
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
            ...$this->notificationAttributes(),
            'type' => 'alert',
            'alert_rule_id' => $rule->id,
        ]);

        $rule->delete();

        $this->assertDatabaseMissing('alert_states', ['id' => $state->id]);
        $this->assertDatabaseHas('notifications', [
            'id' => $notification->id,
            'alert_rule_id' => null,
        ]);
    }

    public function test_deleting_access_token_cascades_registration_and_deliveries_but_keeps_notification(): void
    {
        $user = User::factory()->create();
        $token = $user->createToken('Test Android');
        $registration = $this->createPushRegistration($user, $token->accessToken->id);
        $notification = $user->inboxNotifications()->create($this->notificationAttributes());
        $delivery = $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'pending',
        ]);

        $token->accessToken->delete();

        $this->assertDatabaseMissing('personal_access_tokens', ['id' => $token->accessToken->id]);
        $this->assertDatabaseMissing('push_registrations', ['id' => $registration->id]);
        $this->assertDatabaseMissing('notification_deliveries', ['id' => $delivery->id]);
        $this->assertDatabaseHas('notifications', ['id' => $notification->id]);
    }

    public function test_deleting_notification_cascades_deliveries(): void
    {
        $user = User::factory()->create();
        $notification = $user->inboxNotifications()->create($this->notificationAttributes());
        $registration = $this->createPushRegistration($user);
        $delivery = $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'pending',
        ]);

        $notification->delete();

        $this->assertDatabaseMissing('notification_deliveries', ['id' => $delivery->id]);
        $this->assertDatabaseHas('push_registrations', ['id' => $registration->id]);
    }

    public function test_deleting_push_registration_cascades_deliveries(): void
    {
        $user = User::factory()->create();
        $notification = $user->inboxNotifications()->create($this->notificationAttributes());
        $registration = $this->createPushRegistration($user);
        $delivery = $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'pending',
        ]);

        $registration->delete();

        $this->assertDatabaseMissing('notification_deliveries', ['id' => $delivery->id]);
        $this->assertDatabaseHas('notifications', ['id' => $notification->id]);
    }

    public function test_deleting_user_cascades_user_owned_rows_and_preserves_shared_snapshots(): void
    {
        $user = User::factory()->create(['timezone' => 'Africa/Lagos']);
        $weather = WeatherSnapshot::create($this->weatherAttributes());
        $airQuality = AirQualitySnapshot::create($this->airQualityAttributes());

        $location = $user->userLocation()->create($this->locationAttributes());
        $preference = $user->userPreference()->create();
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
        $briefing = $user->dailyBriefings()->create([
            'local_date' => '2027-01-02',
            'weather_snapshot_id' => $weather->id,
            'status' => 'complete',
            'generated_at' => now(),
        ]);
        $notification = $user->inboxNotifications()->create([
            ...$this->notificationAttributes(),
            'alert_rule_id' => $rule->id,
        ]);
        $registration = $this->createPushRegistration($user);
        $delivery = $notification->deliveries()->create([
            'push_registration_id' => $registration->id,
            'status' => 'pending',
        ]);

        $user->delete();

        $this->assertDatabaseMissing('users', ['id' => $user->id]);
        $this->assertDatabaseMissing('user_locations', ['id' => $location->id]);
        $this->assertDatabaseMissing('user_preferences', ['id' => $preference->id]);
        $this->assertDatabaseMissing('alert_rules', ['id' => $rule->id]);
        $this->assertDatabaseMissing('alert_states', ['id' => $state->id]);
        $this->assertDatabaseMissing('daily_briefings', ['id' => $briefing->id]);
        $this->assertDatabaseMissing('notifications', ['id' => $notification->id]);
        $this->assertDatabaseMissing('push_registrations', ['id' => $registration->id]);
        $this->assertDatabaseMissing('notification_deliveries', ['id' => $delivery->id]);
        $this->assertDatabaseHas('weather_snapshots', ['id' => $weather->id]);
        $this->assertDatabaseHas('air_quality_snapshots', ['id' => $airQuality->id]);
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
    private function airQualityAttributes(): array
    {
        return [
            'cell_lat' => 6.5,
            'cell_lon' => 3.4,
            'provider' => 'open-meteo',
            'model' => 'cams_global',
            'observed_at' => now()->startOfHour(),
            'fetched_at' => now(),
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
            'last_registered_at' => now(),
        ];
    }

    private function createPushRegistration(User $user, ?int $tokenId = null): PushRegistration
    {
        $tokenId ??= $user->createToken('Test Android')->accessToken->id;

        return $user->pushRegistrations()->create([
            ...$this->pushRegistrationAttributes(),
            'personal_access_token_id' => $tokenId,
        ]);
    }
}
