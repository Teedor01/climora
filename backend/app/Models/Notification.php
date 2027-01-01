<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;

class Notification extends Model
{
    protected $fillable = [
        'type',
        'alert_rule_id',
        'severity',
        'title',
        'body',
        'data',
        'dedupe_key',
        'phase',
        'replace_tag',
        'valid_from',
        'valid_until',
        'superseded_at',
        'suppressed_reason',
        'read_at',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'data' => 'array',
            'valid_from' => 'datetime',
            'valid_until' => 'datetime',
            'superseded_at' => 'datetime',
            'read_at' => 'datetime',
        ];
    }

    /**
     * Get the user who owns this notification.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    /**
     * Get the alert rule that produced this notification, if any.
     */
    public function alertRule(): BelongsTo
    {
        return $this->belongsTo(AlertRule::class);
    }

    /**
     * Get the delivery attempts for this notification.
     */
    public function deliveries(): HasMany
    {
        return $this->hasMany(NotificationDelivery::class);
    }
}
