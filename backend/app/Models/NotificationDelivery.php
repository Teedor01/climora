<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class NotificationDelivery extends Model
{
    protected $fillable = [
        'notification_id',
        'push_registration_id',
        'status',
        'attempts',
        'last_error_code',
        'accepted_at',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'attempts' => 'integer',
            'accepted_at' => 'datetime',
        ];
    }

    /**
     * Get the notification for this delivery.
     */
    public function notification(): BelongsTo
    {
        return $this->belongsTo(Notification::class);
    }

    /**
     * Get the push registration targeted by this delivery.
     */
    public function pushRegistration(): BelongsTo
    {
        return $this->belongsTo(PushRegistration::class);
    }
}
