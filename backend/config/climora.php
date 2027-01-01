<?php

return [
    'min_supported_version' => env('CLIMORA_MIN_SUPPORTED_VERSION', '0.1.0'),
    'latest_version' => env('CLIMORA_LATEST_VERSION', '0.1.0'),
    'maintenance' => env('CLIMORA_MAINTENANCE', false),
    'privacy_policy_version' => env('CLIMORA_PRIVACY_POLICY_VERSION', '1.0'),

    // Warning/critical defaults below reproduce the documented assumptions in
    // docs/02-architecture/backend-architecture.md. They require Data Analyst
    // and Business Analyst review. OD-36 still blocks info and humidity values.
    'default_alert_rules' => [
        [
            'condition_type' => 'heat',
            'severity' => 'warning',
            'enabled' => true,
            'threshold_value' => 35.0,
            'clear_value' => 33.0,
            'cooldown_minutes' => 180,
        ],
        [
            'condition_type' => 'heat',
            'severity' => 'critical',
            'enabled' => true,
            'threshold_value' => 40.0,
            'clear_value' => 38.0,
            'cooldown_minutes' => 180,
        ],
        [
            'condition_type' => 'uv',
            'severity' => 'warning',
            'enabled' => true,
            'threshold_value' => 8.0,
            'clear_value' => 7.0,
            'cooldown_minutes' => 180,
        ],
        [
            'condition_type' => 'uv',
            'severity' => 'critical',
            'enabled' => true,
            'threshold_value' => 11.0,
            'clear_value' => 10.0,
            'cooldown_minutes' => 180,
        ],
        [
            'condition_type' => 'rain',
            'severity' => 'warning',
            'enabled' => true,
            'threshold_value' => 10.0,
            'clear_value' => 5.0,
            'cooldown_minutes' => 180,
        ],
        [
            'condition_type' => 'rain',
            'severity' => 'critical',
            'enabled' => true,
            'threshold_value' => 30.0,
            'clear_value' => 15.0,
            'cooldown_minutes' => 180,
        ],
        [
            'condition_type' => 'strong_wind',
            'severity' => 'warning',
            'enabled' => true,
            'threshold_value' => 50.0,
            'clear_value' => 40.0,
            'cooldown_minutes' => 180,
        ],
        [
            'condition_type' => 'strong_wind',
            'severity' => 'critical',
            'enabled' => true,
            'threshold_value' => 70.0,
            'clear_value' => 60.0,
            'cooldown_minutes' => 180,
        ],
    ],
];
