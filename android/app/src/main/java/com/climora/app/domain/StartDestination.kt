package com.climora.app.domain

import java.time.Instant

enum class Start { WELCOME, VERIFY_EMAIL, HOME }

/** What is known locally about the account. Holds no credentials. */
data class AccountState(val pendingVerification: Boolean, val expiresAt: String?)

object StartDecision {
    fun decide(hasToken: Boolean, state: AccountState, now: Instant): Start {
        if (!hasToken) return Start.WELCOME
        val expiry = state.expiresAt?.let { runCatching { Instant.parse(it) }.getOrNull() }
        if (expiry != null && !expiry.isAfter(now)) return Start.WELCOME
        return if (state.pendingVerification) Start.VERIFY_EMAIL else Start.HOME
    }
}
