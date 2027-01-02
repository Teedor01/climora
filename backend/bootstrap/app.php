
<?php

use App\Http\Middleware\AppVersionGate;
use App\Http\Middleware\EnsureEmailIsVerified;
use App\Http\Middleware\RequestId;
use Illuminate\Auth\AuthenticationException;
use Illuminate\Foundation\Application;
use Illuminate\Foundation\Configuration\Exceptions;
use Illuminate\Foundation\Configuration\Middleware;
use Illuminate\Http\Exceptions\ThrottleRequestsException;
use Illuminate\Http\Request;
use Illuminate\Validation\ValidationException;
use Symfony\Component\HttpKernel\Exception\HttpExceptionInterface;

return Application::configure(basePath: dirname(__DIR__))
    ->withRouting(
        web: __DIR__.'/../routes/web.php',
        api: __DIR__.'/../routes/api.php',
        apiPrefix: 'api/v1',
        commands: __DIR__.'/../routes/console.php',
        health: '/up',
    )
    ->withMiddleware(function (Middleware $middleware): void {
        $middleware->alias([
            'verified.api' => EnsureEmailIsVerified::class,
        ]);

        $middleware->api(append: [
            RequestId::class,
            AppVersionGate::class,
        ]);
    })
    ->withExceptions(function (Exceptions $exceptions): void {
        $exceptions->shouldRenderJsonWhen(
            fn (Request $request) => $request->is('api/*') || $request->expectsJson(),
        );

        $exceptions->render(function (ValidationException $exception, Request $request) {
            if (! $request->is('api/*')) {
                return null;
            }

            return response()->json([
                'error' => [
                    'code' => 'validation_failed',
                    'message' => 'The given data was invalid.',
                    'details' => $exception->errors(),
                    'request_id' => $request->attributes->get('request_id'),
                ],
            ], 422)->header('X-Request-ID', $request->attributes->get('request_id'));
        });

        $exceptions->render(function (AuthenticationException $exception, Request $request) {
            if (! $request->is('api/*')) {
                return null;
            }

            return response()->json([
                'error' => [
                    'code' => 'unauthenticated',
                    'message' => 'Authentication is required to access this resource.',
                    'details' => (object) [],
                    'request_id' => $request->attributes->get('request_id'),
                ],
            ], 401)->header('X-Request-ID', $request->attributes->get('request_id'));
        });

        $exceptions->render(function (ThrottleRequestsException $exception, Request $request) {
            if (! $request->is('api/*')) {
                return null;
            }

            return response()->json([
                'error' => [
                    'code' => 'rate_limited',
                    'message' => 'Too many requests. Please try again later.',
                    'details' => (object) [],
                    'request_id' => $request->attributes->get('request_id'),
                ],
            ], 429, $exception->getHeaders())
                ->header('X-Request-ID', $request->attributes->get('request_id'));
        });

        $exceptions->render(function (HttpExceptionInterface $exception, Request $request) {
            if (! $request->is('api/*')) {
                return null;
            }

            $status = $exception->getStatusCode();

            [$code, $message] = match ($status) {
                400 => ['invalid_request', 'The request is malformed or invalid.'],
                403 => ['forbidden', 'You are not authorized to access this resource.'],
                404 => ['not_found', 'The requested resource was not found.'],
                405 => ['method_not_allowed', 'The request method is not supported.'],
                default => ['http_error', 'The request could not be completed.'],
            };

            return response()->json([
                'error' => [
                    'code' => $code,
                    'message' => $message,
                    'details' => (object) [],
                    'request_id' => $request->attributes->get('request_id'),
                ],
            ], $status)->header('X-Request-ID', $request->attributes->get('request_id'));
        });

        $exceptions->render(function (Throwable $exception, Request $request) {
            if (! $request->is('api/*')) {
                return null;
            }

            return response()->json([
                'error' => [
                    'code' => 'server_error',
                    'message' => 'An unexpected server error occurred.',
                    'details' => (object) [],
                    'request_id' => $request->attributes->get('request_id'),
                ],
            ], 500)->header('X-Request-ID', $request->attributes->get('request_id'));
        });
    })->create();
