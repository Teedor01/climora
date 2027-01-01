<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class AirQualitySnapshot extends Model
{
    protected $fillable = [
        'cell_lat',
        'cell_lon',
        'provider',
        'model',
        'grid_km',
        'observed_at',
        'fetched_at',
        'us_aqi',
        'european_aqi',
        'pm2_5',
        'pm10',
        'ozone',
    ];

    /**
     * Get the attributes that should be cast.
     *
     * @return array<string, string>
     */
    protected function casts(): array
    {
        return [
            'cell_lat' => 'decimal:1',
            'cell_lon' => 'decimal:1',
            'grid_km' => 'integer',
            'observed_at' => 'datetime',
            'fetched_at' => 'datetime',
            'us_aqi' => 'integer',
            'european_aqi' => 'integer',
            'pm2_5' => 'decimal:1',
            'pm10' => 'decimal:1',
            'ozone' => 'decimal:1',
        ];
    }
}
