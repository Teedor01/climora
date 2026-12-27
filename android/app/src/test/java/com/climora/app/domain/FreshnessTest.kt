package com.climora.app.domain

import java.time.Duration
import java.time.Instant
import org.junit.Assert.assertEquals
import org.junit.Test

class FreshnessTest {
    private val fetchedAt = Instant.parse("2026-12-26T04:00:00Z")

    private fun after(age: Duration) = Freshness.of(fetchedAt, fetchedAt.plus(age))

    @Test
    fun `data up to 90 minutes old is fresh`() {
        assertEquals(Freshness.FRESH, after(Duration.ZERO))
        assertEquals(Freshness.FRESH, after(Duration.ofMinutes(90)))
    }

    @Test
    fun `data over 90 minutes and up to 6 hours old is stale`() {
        assertEquals(Freshness.STALE, after(Duration.ofMinutes(90).plusSeconds(1)))
        assertEquals(Freshness.STALE, after(Duration.ofHours(6)))
    }

    @Test
    fun `data over 6 hours old is expired`() {
        assertEquals(Freshness.EXPIRED, after(Duration.ofHours(6).plusSeconds(1)))
    }
}
