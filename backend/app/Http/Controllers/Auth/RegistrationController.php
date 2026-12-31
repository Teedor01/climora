<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use App\Models\User;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Validation\Rules\Password;

class RegistrationController extends Controller
{
    public function __invoke(Request $request): JsonResponse
    {
        $validated = $request->validate([
            'name' => ['required', 'string', 'max:120'],
            'email' => ['required', 'string', 'email', 'max:255', 'unique:users,email'],
            'password' => ['required', 'confirmed', Password::min(10)],
            'accept_privacy' => ['required', 'accepted'],
            'device_name' => ['required', 'string', 'max:255'],
        ]);

        $result = DB::transaction(function () use ($validated) {
            $user = User::create([
                'name' => $validated['name'],
                'email' => $validated['email'],
                'password' => $validated['password'],
            ]);

            $user->consented_at = now();
            $user->save();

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
