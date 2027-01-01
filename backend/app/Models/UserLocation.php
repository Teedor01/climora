<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\BelongsTo;

class UserLocation extends Model
{
    protected $fillable = [
        'latitude',
        'longitude',
        'cell_lat',
        'cell_lon',
        'place_name',
        'timezone',
        'source',
        'consented_at',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'latitude' => 'decimal:3',
            'longitude' => 'decimal:3',
            'cell_lat' => 'decimal:1',
            'cell_lon' => 'decimal:1',
            'consented_at' => 'datetime',
        ];
    }

    /**
     * Get the user who owns this location.
     */
    public function user(): BelongsTo
    {
        return $this->belongsTo(User::class);
    }
}
