<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use App\Models\User;
use Closure;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use Illuminate\Validation\Rules\Password;

class RegistrationController extends Controller
{
    public function __invoke(Request $request): JsonResponse
    {
        $validated = $request->validate([
            'name' => ['required', 'string', 'max:120'],
            'email' => ['required', 'string', 'email', 'max:255', 'unique:users,email'],
            'password' => [
                'required',
                'confirmed',
                Password::min(10),
                function (string $attribute, mixed $value, Closure $fail): void {
                    if (is_string($value) && strlen($value) > 72) {
                        $fail('The password may not exceed 72 bytes.');
                    }
                },
            ],
            'accept_privacy' => ['required', 'accepted'],
            'device_name' => ['required', 'string', 'max:255'],
        ]);

        $result = DB::transaction(function () use ($validated) {
            $user = User::create([
                'name' => $validated['name'],
                'email' => $validated['email'],
                'password' => $validated['password'],
            ]);

            $user->forceFill([
                'consented_at' => now(),
                'privacy_policy_version' => config('climora.privacy_policy_version'),
            ])->save();

            // Database defaults define the initial preference values.
            $user->userPreference()->create();

            // Preventive info and humidity rules remain excluded until OD-36 is resolved.
            $defaultAlertRules = config('climora.default_alert_rules', []);
            if ($defaultAlertRules !== []) {
                $user->alertRules()->createMany($defaultAlertRules);
            }

            $expiresAt = now()->addMinutes(
                (int) config('sanctum.expiration')
            );

            $token = $user->createToken(
                $validated['device_name'],
                ['*'],
                $expiresAt
            );

            return [
                'user' => $user,
                'token' => $token->plainTextToken,
                'expires_at' => $expiresAt,
            ];
        });

        $result['user']->sendEmailVerificationNotification();

        Log::channel('security')->info('auth.registration.succeeded', [
            'user_id' => $result['user']->id,
            'request_id' => $request->attributes->get('request_id'),
        ]);

        return response()->json([
            'data' => [
                'token' => $result['token'],
                'expires_at' => $result['expires_at']->toISOString(),
                'user' => [
                    'id' => $result['user']->id,
                    'name' => $result['user']->name,
                    'email' => $result['user']->email,
                    'email_verified' => $result['user']->hasVerifiedEmail(),
                ],
            ],
        ], 201);
    }
}
