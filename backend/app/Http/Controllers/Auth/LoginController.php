<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use App\Models\User;
use App\Support\DummyPasswordHash;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\Log;
use Illuminate\Validation\ValidationException;

class LoginController extends Controller
{
    public function __construct(
        private readonly DummyPasswordHash $dummyPasswordHash,
    ) {}

    public function __invoke(Request $request): JsonResponse
    {
        $validated = $request->validate([
            'email' => ['required', 'string', 'email'],
            'password' => ['required', 'string'],
            'device_name' => ['required', 'string', 'max:255'],
        ]);

        $user = User::where('email', $validated['email'])->first();

        $passwordMatches = Hash::check(
            $validated['password'],
            $user?->password ?? $this->dummyPasswordHash->get()
        );

        if (! $user || ! $passwordMatches) {
            Log::channel('security')->warning('auth.login.failed', [
                'user_id' => $user?->id,
                'request_id' => $request->attributes->get('request_id'),
            ]);

            throw ValidationException::withMessages([
                'email' => ['The provided credentials are incorrect.'],
            ]);
        }

        $expiresAt = now()->addMinutes(
            (int) config('sanctum.expiration')
        );

        $token = $user->createToken(
            $validated['device_name'],
            ['*'],
            $expiresAt
        );

        Log::channel('security')->info('auth.login.succeeded', [
            'user_id' => $user->id,
            'request_id' => $request->attributes->get('request_id'),
        ]);

        return response()->json([
            'data' => [
                'token' => $token->plainTextToken,
                'expires_at' => $expiresAt->toISOString(),
                'user' => [
                    'id' => $user->id,
                    'name' => $user->name,
                    'email' => $user->email,
                    'email_verified' => $user->hasVerifiedEmail(),
                ],
            ],
        ]);
    }
}
