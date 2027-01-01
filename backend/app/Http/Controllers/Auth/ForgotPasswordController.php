<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Password;

class ForgotPasswordController extends Controller
{
    public function __invoke(Request $request): JsonResponse
    {
        $request->validate([
            'email' => ['required', 'string', 'email', 'max:255'],
        ]);

        Password::sendResetLink([
            'email' => $request->input('email'),
        ]);

        // Deliberately identical for known and unknown email addresses.
        return response()->json([
            'data' => [
                'message' => 'If an account exists for that address, a password reset email has been queued.',
            ],
        ], 202);
    }
}
