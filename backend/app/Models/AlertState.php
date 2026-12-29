<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class AlertState extends Model
{
    protected $fillable = [
        'alert_rule_id',
        'status',
        'episode_started_at',
        'last_evaluated_at',
        'last_value',
        'last_notified_at',
        'cooldown_until',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'episode_started_at' => 'datetime',
            'last_evaluated_at' => 'datetime',
            'last_value' => 'decimal:1',
            'last_notified_at' => 'datetime',
            'cooldown_until' => 'datetime',
        ];
    }

    /**
     * Get the user who owns this alert state.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    /**
     * Get the alert rule associated with this state.
     */
    public function alertRule(): BelongsTo
    {
        return $this->belongsTo(AlertRule::class);
    }
}
