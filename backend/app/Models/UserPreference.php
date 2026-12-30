<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class UserPreference extends Model
{
    protected $fillable = [
        'temperature_unit',
        'wind_unit',
        'time_format',
        'push_enabled',
        'quiet_hours_enabled',
        'quiet_start',
        'quiet_end',
        'min_notify_severity',
        'air_quality_enabled',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'push_enabled' => 'boolean',
            'quiet_hours_enabled' => 'boolean',
            'air_quality_enabled' => 'boolean',
        ];
    }

    /**
     * Get the user who owns these preferences.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
