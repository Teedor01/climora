<?php

namespace App\Support;

use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

final class DummyPasswordHash
{
    public function get(): string
    {
        $driver = (string) config('hashing.driver', 'bcrypt');

        $costParameters = match ($driver) {
            'bcrypt' => [
                'rounds' => config('hashing.bcrypt.rounds', 12),
            ],
            'argon', 'argon2id' => [
                'memory' => config('hashing.argon.memory', 65536),
                'threads' => config('hashing.argon.threads', 1),
                'time' => config('hashing.argon.time', 4),
            ],
            default => [],
        };

        $key = 'auth:dummy-password-hash:'.hash('sha256', json_encode([
            'driver' => $driver,
            'cost' => $costParameters,
        ]));

        return Cache::rememberForever(
            $key,
            fn (): string => Hash::make(Str::random(64))
        );
    }
}
