<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Database\Eloquent\Relations\HasOne;

class AlertRule extends Model
{
    protected $fillable = [
        'condition_type',
        'severity',
        'enabled',
        'threshold_value',
        'clear_value',
        'cooldown_minutes',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'enabled' => 'boolean',
            'threshold_value' => 'decimal:1',
            'clear_value' => 'decimal:1',
            'cooldown_minutes' => 'integer',
        ];
    }

    /**
     * Get the user who owns this alert rule.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    /**
     * Get the state associated with this alert rule.
     */
    public function alertState(): HasOne
    {
        return $this->hasOne(AlertState::class)
            ->withAttributes([
                'user_id' => $this->user_id,
            ]);
    }

    /**
     * Get the notifications produced by this alert rule.
     */
    public function notifications(): HasMany
    {
        return $this->hasMany(Notification::class);
    }
}
