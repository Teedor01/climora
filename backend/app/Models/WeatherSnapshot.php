<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;
use Illuminate\Database\Eloquent\Relations\HasMany;

class WeatherSnapshot extends Model
{
    protected $fillable = [
        'cell_lat',
        'cell_lon',
        'provider',
        'observed_at',
        'fetched_at',
        'temperature_c',
        'apparent_temperature_c',
        'relative_humidity_pct',
        'precipitation_mm',
        'precipitation_probability_pct',
        'wind_speed_kmh',
        'wind_gust_kmh',
        'uv_index',
        'weather_code',
        'is_day',
        'forecast',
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
            'observed_at' => 'datetime',
            'fetched_at' => 'datetime',
            'temperature_c' => 'decimal:1',
            'apparent_temperature_c' => 'decimal:1',
            'relative_humidity_pct' => 'integer',
            'precipitation_mm' => 'decimal:1',
            'precipitation_probability_pct' => 'integer',
            'wind_speed_kmh' => 'decimal:1',
            'wind_gust_kmh' => 'decimal:1',
            'uv_index' => 'decimal:1',
            'weather_code' => 'integer',
            'is_day' => 'boolean',
            'forecast' => 'array',
        ];
    }

    /**
     * Get the daily briefings generated from this snapshot.
     */
    public function dailyBriefings(): HasMany
    {
        return $this->hasMany(DailyBriefing::class);
    }
}
