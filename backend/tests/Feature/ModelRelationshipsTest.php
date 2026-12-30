<?php

namespace Tests\Feature;

use App\Models\AlertRule;
use App\Models\AlertState;
use App\Models\User;
use App\Models\UserPreference;
use Illuminate\Database\QueryException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class ModelRelationshipsTest extends TestCase
{
    use RefreshDatabase;

    public function test_user_has_one_preference(): void
    {
        $user = User::factory()->create();

        $preference = $user->userPreference()->create([
            'temperature_unit' => 'c',
            'wind_unit' => 'kmh',
            'time_format' => '24h',
        ]);

        $this->assertInstanceOf(UserPreference::class, $preference);
        $this->assertEquals($user->id, $preference->user_id);
        $this->assertTrue($user->userPreference->is($preference));
    }

    public function test_user_has_many_alert_rules(): void
    {
        $user = User::factory()->create();

        $user->alertRules()->create([
            'condition_type' => 'temperature',
            'severity' => 'warning',
            'threshold_value' => 35.0,
            'clear_value' => 32.0,
        ]);

        $user->alertRules()->create([
            'condition_type' => 'temperature',
            'severity' => 'critical',
            'threshold_value' => 40.0,
            'clear_value' => 37.0,
        ]);

        $this->assertCount(2, $user->alertRules);
        $this->assertInstanceOf(AlertRule::class, $user->alertRules->first());
    }

    public function test_user_has_many_alert_states(): void
    {
        $user = User::factory()->create();

        $rule = $user->alertRules()->create([
            'condition_type' => 'temperature',
            'severity' => 'warning',
            'threshold_value' => 35.0,
            'clear_value' => 32.0,
        ]);

        $state = $user->alertStates()->create([
            'alert_rule_id' => $rule->id,
            'status' => 'active',
            'last_evaluated_at' => now(),
            'last_value' => 36.5,
        ]);

        $this->assertInstanceOf(AlertState::class, $state);
        $this->assertEquals($user->id, $state->user_id);
        $this->assertTrue($user->alertStates->contains($state));
        $this->assertTrue($rule->alertState->is($state));
    }

    public function test_alert_rule_relationship_sets_user_id_when_creating_alert_state(): void
    {
        $user = User::factory()->create();

        $rule = $user->alertRules()->create([
            'condition_type' => 'temperature',
            'severity' => 'warning',
            'threshold_value' => 35.0,
            'clear_value' => 32.0,
        ]);

        $state = $rule->alertState()->create([
            'status' => 'active',
            'last_evaluated_at' => now(),
            'last_value' => 36.5,
        ]);

        $this->assertSame($user->id, $state->user_id);
        $this->assertSame($rule->id, $state->alert_rule_id);
        $this->assertTrue($rule->alertState->is($state));
    }

    public function test_alert_rule_and_alert_state_belong_to_the_correct_user(): void
    {
        $user = User::factory()->create();
        $anotherUser = User::factory()->create();

        $rule = $user->alertRules()->create([
            'condition_type' => 'air_quality',
            'severity' => 'warning',
            'threshold_value' => 100.0,
            'clear_value' => 80.0,
        ]);

        $state = $user->alertStates()->create([
            'alert_rule_id' => $rule->id,
            'status' => 'active',
            'last_evaluated_at' => now(),
            'last_value' => 105.0,
        ]);

        $this->assertTrue($rule->user->is($user));
        $this->assertTrue($state->user->is($user));
        $this->assertCount(0, $anotherUser->alertRules);
        $this->assertCount(0, $anotherUser->alertStates);
    }

    public function test_alert_state_cannot_reference_another_users_alert_rule(): void
    {
        $user = User::factory()->create();
        $anotherUser = User::factory()->create();

        $anotherUsersRule = $anotherUser->alertRules()->create([
            'condition_type' => 'temperature',
            'severity' => 'warning',
            'threshold_value' => 35.0,
            'clear_value' => 32.0,
        ]);

        $this->expectException(QueryException::class);

        $state = new AlertState;

        // Deliberately bypass mass-assignment protection
        // to verify the database ownership constraint itself.
        $state->forceFill([
            'user_id' => $user->id,
            'alert_rule_id' => $anotherUsersRule->id,
            'status' => 'active',
            'last_evaluated_at' => now(),
        ]);

        $state->save();
    }

    public function test_user_id_cannot_be_mass_assigned_on_child_models(): void
    {
        $anotherUser = User::factory()->create();

        $preference = new UserPreference([
            'user_id' => $anotherUser->id,
            'temperature_unit' => 'f',
        ]);

        $rule = new AlertRule([
            'user_id' => $anotherUser->id,
            'condition_type' => 'temperature',
            'severity' => 'warning',
            'threshold_value' => 35.0,
            'clear_value' => 32.0,
        ]);

        $state = new AlertState([
            'user_id' => $anotherUser->id,
            'alert_rule_id' => 1,
            'status' => 'active',
            'last_evaluated_at' => now(),
        ]);

        $this->assertNull($preference->user_id);
        $this->assertNull($rule->user_id);
        $this->assertNull($state->user_id);
    }
}
