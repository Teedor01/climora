<?php

return [

    // Scheduler and queue checks need cron and a worker, so they are
    // switched on for servers and left off for local development.
    'check_heartbeats' => (bool) env('HEALTH_CHECK_HEARTBEATS', false),

    'scheduler_max_age' => 180,

    'queue_max_age' => 900,

    // Seconds a heartbeat may be dated in the future before it is rejected
    'clock_skew' => 30,

];
