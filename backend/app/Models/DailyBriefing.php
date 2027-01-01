<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class DailyBriefing extends Model
{
    protected $fillable = [
        'local_date',
        'weather_snapshot_id',
        'status',
        'content',
        'model_scores',
        'model_version',
        'generated_at',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'local_date' => 'date',
            'content' => 'array',
            'model_scores' => 'array',
            'generated_at' => 'datetime',
        ];
    }

    /**
     * Get the user who owns this briefing.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }

    /**
     * Get the weather snapshot used to generate this briefing.
     */
    public function weatherSnapshot(): BelongsTo
    {
        return $this->belongsTo(WeatherSnapshot::class);
    }
}
