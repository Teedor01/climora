# Diagram 05: Data model

Entity relationships for the MySQL database.
Column details are in [Database schema](../03-technical-specs/database-schema.md).

```mermaid
erDiagram
    USERS ||--o| USER_LOCATIONS : has
    USERS ||--|| USER_PREFERENCES : has
    USERS ||--o{ ALERT_RULES : owns
    ALERT_RULES ||--|| ALERT_STATES : tracks
    USERS ||--o{ ALERT_STATES : owns
    USERS ||--o{ DAILY_BRIEFINGS : receives
    USERS ||--o{ NOTIFICATIONS : receives
    NOTIFICATIONS ||--o{ NOTIFICATION_DELIVERIES : produces
    USERS ||--o{ PERSONAL_ACCESS_TOKENS : holds
    PERSONAL_ACCESS_TOKENS ||--o| PUSH_REGISTRATIONS : "one per install"
    USERS ||--o{ PUSH_REGISTRATIONS : registers
    PUSH_REGISTRATIONS ||--o{ NOTIFICATION_DELIVERIES : targets
    DAILY_BRIEFINGS }o--o| WEATHER_SNAPSHOTS : "built from"
    USER_LOCATIONS }o..o{ WEATHER_SNAPSHOTS : "joined by cell"
    USER_LOCATIONS }o..o{ AIR_QUALITY_SNAPSHOTS : "joined by cell"

    USERS {
        bigint id PK
        string email UK
        string timezone
    }
    USER_LOCATIONS {
        bigint user_id FK
        decimal cell_lat
        decimal cell_lon
        string source
    }
    WEATHER_SNAPSHOTS {
        bigint id PK
        decimal cell_lat
        decimal cell_lon
        datetime observed_at
    }
    AIR_QUALITY_SNAPSHOTS {
        bigint id PK
        decimal cell_lat
        decimal cell_lon
        datetime observed_at
    }
    ALERT_RULES {
        bigint id PK
        bigint user_id FK
        string condition_type
        string severity
    }
    ALERT_STATES {
        bigint alert_rule_id FK
        bigint user_id FK
        string status
    }
    NOTIFICATIONS {
        bigint id PK
        string dedupe_key
    }
    PUSH_REGISTRATIONS {
        bigint id PK
        bigint personal_access_token_id FK
        string registration_hash UK
    }
    NOTIFICATION_DELIVERIES {
        bigint notification_id FK
        bigint push_registration_id FK
        string status
    }
```

**Reading the diagram.** Every user-owned table hangs off `users`. Weather and air-quality snapshots are shared by location cell and never reference a user, so the link to `user_locations` is a join on cell values and not a foreign key. Each app installation has one access token and at most one push registration.

For alert states, the database enforces ownership with a composite foreign key: (`user_id`, `alert_rule_id`) references (`user_id`, `id`) on `alert_rules`. A supporting unique index exists on `alert_rules` (`user_id`, `id`).
