<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Laravel\Sanctum\PersonalAccessToken;

class PushRegistration extends Model
{
    protected $fillable = [
        'personal_access_token_id',
        'registration_id',
        'registration_hash',
        'platform',
        'app_version',
        'notifications_enabled',
        'is_active',
        'last_registered_at',
        'last_success_at',
        'last_failure_at',
        'failure_count',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'notifications_enabled' => 'boolean',
            'is_active' => 'boolean',
            'last_registered_at' => 'datetime',
            'last_success_at' => 'datetime',
            'last_failure_at' => 'datetime',
            'failure_count' => 'integer',
        ];
    }

    /**
     * Get the user who owns this registration.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    /**
     * Get the Sanctum token for the installation.
     */
    public function personalAccessToken(): BelongsTo
    {
        return $this->belongsTo(PersonalAccessToken::class);
    }

    /**
     * Get the deliveries sent to this registration.
     */
    public function deliveries(): HasMany
    {
        return $this->hasMany(NotificationDelivery::class);
    }
}
