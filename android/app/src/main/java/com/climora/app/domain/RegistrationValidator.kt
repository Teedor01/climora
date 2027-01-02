package com.climora.app.domain

/** Mirrors the backend rules in RegistrationController. The server stays the authority. */
enum class Field { NAME, EMAIL, PASSWORD, CONFIRMATION, PRIVACY }

enum class FieldProblem { REQUIRED, TOO_LONG, INVALID_EMAIL, TOO_SHORT, MISMATCH }

data class RegistrationInput(
    val name: String = "",
    val email: String = "",
    val password: String = "",
    val confirmation: String = "",
    val acceptedPrivacy: Boolean = false,
) {
    /** Never let credentials reach a log through toString(). */
    override fun toString() = "RegistrationInput(redacted)"
}

object RegistrationValidator {
    private val EMAIL = Regex("""^[^\s@]+@[^\s@]+\.[^\s@]+$""")
    const val NAME_MAX = 120
    const val EMAIL_MAX = 255
    const val PASSWORD_MIN = 10

    fun validate(input: RegistrationInput): Map<Field, FieldProblem> = buildMap {
        val name = input.name.trim()
        val email = input.email.trim()
        when {
            name.isEmpty() -> put(Field.NAME, FieldProblem.REQUIRED)
            name.codePointCount(0, name.length) > NAME_MAX -> put(Field.NAME, FieldProblem.TOO_LONG)
        }
        when {
            email.isEmpty() -> put(Field.EMAIL, FieldProblem.REQUIRED)
            email.length > EMAIL_MAX -> put(Field.EMAIL, FieldProblem.TOO_LONG)
            !EMAIL.matches(email) -> put(Field.EMAIL, FieldProblem.INVALID_EMAIL)
        }
        val length = input.password.codePointCount(0, input.password.length)
        when {
            length == 0 -> put(Field.PASSWORD, FieldProblem.REQUIRED)
            length < PASSWORD_MIN -> put(Field.PASSWORD, FieldProblem.TOO_SHORT)
        }
        when {
            input.confirmation.isEmpty() -> put(Field.CONFIRMATION, FieldProblem.REQUIRED)
            input.confirmation != input.password -> put(Field.CONFIRMATION, FieldProblem.MISMATCH)
        }
        if (!input.acceptedPrivacy) put(Field.PRIVACY, FieldProblem.REQUIRED)
    }
}
