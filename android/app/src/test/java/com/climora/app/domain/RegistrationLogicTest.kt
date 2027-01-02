package com.climora.app.domain

import java.time.Instant
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class RegistrationLogicTest {
    private val valid = RegistrationInput("Ada", "ada@example.com", "longenough1", "longenough1", true)
    private val now = Instant.parse("2026-12-31T12:00:00Z")

    @Test
    fun validInputHasNoProblems() {
        assertTrue(RegistrationValidator.validate(valid).isEmpty())
    }

    @Test
    fun emptyFormFlagsEveryField() {
        assertEquals(Field.entries.toSet(), RegistrationValidator.validate(RegistrationInput()).keys)
    }

    @Test
    fun shortPasswordAndMismatchAreReported() {
        val problems = RegistrationValidator.validate(valid.copy(password = "short", confirmation = "other"))
        assertEquals(FieldProblem.TOO_SHORT, problems[Field.PASSWORD])
        assertEquals(FieldProblem.MISMATCH, problems[Field.CONFIRMATION])
    }

    @Test
    fun inputNeverPrintsCredentials() {
        assertEquals("RegistrationInput(redacted)", valid.toString())
    }

    @Test
    fun startDependsOnTokenExpiryAndVerification() {
        val pending = AccountState(true, "2027-03-31T12:00:00.000000Z")
        assertEquals(Start.WELCOME, StartDecision.decide(false, pending, now))
        assertEquals(Start.VERIFY_EMAIL, StartDecision.decide(true, pending, now))
        assertEquals(Start.HOME, StartDecision.decide(true, pending.copy(pendingVerification = false), now))
        assertEquals(Start.WELCOME, StartDecision.decide(true, pending.copy(expiresAt = "2026-01-01T00:00:00Z"), now))
    }
}
