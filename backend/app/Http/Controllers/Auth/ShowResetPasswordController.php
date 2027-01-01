<?php

namespace App\Http\Controllers\Auth;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;
use Symfony\Component\HttpFoundation\Response;

class ShowResetPasswordController extends Controller
{
    public function __invoke(Request $request, string $token): Response
    {
        return response()
            ->view('auth.reset-password', [
                'token' => $token,
                'email' => $request->query('email', ''),
            ])
            ->header('Cache-Control', 'no-store, private');
    }
}
