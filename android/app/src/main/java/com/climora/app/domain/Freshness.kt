package com.climora.app.domain

import java.time.Duration
import java.time.Instant

enum class Freshness {
    FRESH,
    STALE,
    EXPIRED,
    ;

    companion object {
        private val STALE_AFTER: Duration = Duration.ofMinutes(90)
        private val EXPIRED_AFTER: Duration = Duration.ofHours(6)

        /** Data is stale when older than 90 minutes and expired when older than 6 hours. */
        fun of(fetchedAt: Instant, now: Instant): Freshness {
            val age = Duration.between(fetchedAt, now)
            return when {
                age > EXPIRED_AFTER -> EXPIRED
                age > STALE_AFTER -> STALE
                else -> FRESH
            }
        }
    }
}
