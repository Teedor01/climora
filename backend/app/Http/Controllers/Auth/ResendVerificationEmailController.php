<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Log;

class ResendVerificationEmailController extends Controller
{
    public function __invoke(Request $request): JsonResponse
    {
        $user = $request->user();

        if (! $user->hasVerifiedEmail()) {
            $user->sendEmailVerificationNotification();

            Log::channel('security')->info('auth.verification_email_queued', [
                'user_id' => $user->id,
                'request_id' => $request->attributes->get('request_id'),
            ]);
        }

        return response()->json([
            'data' => [
                'message' => 'If your account requires verification, a verification email has been queued.',
            ],
        ], 202);
    }
}
