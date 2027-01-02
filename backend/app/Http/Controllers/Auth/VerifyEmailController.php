<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use App\Models\User;
use Illuminate\Auth\Events\Verified;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Log;
use Symfony\Component\HttpFoundation\Response;

class VerifyEmailController extends Controller
{
    public function __invoke(Request $request, string $id, string $hash): Response
    {
        $user = User::findOrFail($id);

        abort_unless(
            hash_equals(sha1($user->getEmailForVerification()), $hash),
            403,
        );

        if (! $user->hasVerifiedEmail()) {
            $user->markEmailAsVerified();
            event(new Verified($user));

            Log::channel('security')->info('auth.email_verified', [
                'user_id' => $user->id,
                'request_id' => $request->attributes->get('request_id'),
            ]);
        }

        return response()
            ->view('auth.email-verified')
            ->header('Cache-Control', 'no-store, private');
    }
}
