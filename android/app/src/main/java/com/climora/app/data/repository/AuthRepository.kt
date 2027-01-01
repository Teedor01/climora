package com.climora.app.data.repository

import com.climora.app.data.api.ApiClientFactory
import com.climora.app.data.api.ApiError
import com.climora.app.data.api.AuthApi
import com.climora.app.data.api.RegisterRequest
import com.climora.app.data.security.TokenStore
import com.climora.app.domain.AccountState
import com.climora.app.domain.Field
import com.climora.app.domain.RegistrationInput
import com.climora.app.domain.Start
import com.climora.app.domain.StartDecision
import java.io.IOException
import java.time.Instant
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.serialization.decodeFromString
import kotlinx.serialization.SerializationException
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.decodeFromJsonElement

sealed interface RegisterResult {
    data class Success(val start: Start) : RegisterResult
    data class Invalid(val errors: Map<Field, String>) : RegisterResult
    data object Offline : RegisterResult
    data object TooManyAttempts : RegisterResult
    data object UpdateRequired : RegisterResult
    data object NotSaved : RegisterResult
    data object ServerProblem : RegisterResult
}

class AuthRepository(
    private val api: () -> AuthApi,
    private val tokenStore: TokenStore,
    private val accountStore: AccountStateStore,
    private val ioDispatcher: CoroutineDispatcher = Dispatchers.IO,
    private val now: () -> Instant = Instant::now,
) {
    suspend fun startDestination(): Start = withContext(ioDispatcher) {
        val start = StartDecision.decide(tokenStore.read() != null, accountStore.read(), now())
        if (start == Start.WELCOME) signOutLocally()
        start
    }

    suspend fun discardSession() = withContext(ioDispatcher) { signOutLocally() }

    private fun signOutLocally() {
        tokenStore.clear()
        accountStore.clear()
    }

    suspend fun register(input: RegistrationInput, deviceName: String): RegisterResult =
        withContext(ioDispatcher) {
            try {
                val response = api().register(
                    RegisterRequest(
                        name = input.name.trim(),
                        email = input.email.trim(),
                        password = input.password,
                        passwordConfirmation = input.confirmation,
                        acceptPrivacy = input.acceptedPrivacy,
                        deviceName = deviceName.take(255),
                    ),
                )
                val data = response.body()?.data
                when {
                    response.code() == 201 && data != null ->
                        save(data.token, data.expiresAt, data.user.emailVerified)
                    response.code() == 422 -> invalid(response.errorBody()?.string().orEmpty())
                    response.code() == 429 -> RegisterResult.TooManyAttempts
                    response.code() == 426 -> RegisterResult.UpdateRequired
                    else -> RegisterResult.ServerProblem
                }
            } catch (_: IOException) {
                RegisterResult.Offline
            } catch (_: SerializationException) {
                RegisterResult.ServerProblem
            }
        }

    private fun save(token: String, expiresAt: String, verified: Boolean): RegisterResult =
        try {
            accountStore.write(AccountState(pendingVerification = !verified, expiresAt = expiresAt))
            tokenStore.write(token)
            RegisterResult.Success(if (verified) Start.HOME else Start.VERIFY_EMAIL)
        } catch (e: CancellationException) {
            throw e
        } catch (_: Exception) {
            // Keystore failures surface as several unrelated exception types.
            runCatching { signOutLocally() }
            RegisterResult.NotSaved
        }

    private fun invalid(body: String): RegisterResult {
        val json = ApiClientFactory.json
        val parsed = runCatching {
            val error = json.decodeFromString<ApiError>(body)
            error.errors ?: (error.error?.details as? JsonObject)
                ?.let { json.decodeFromJsonElement<Map<String, List<String>>>(it) }
        }.getOrNull().orEmpty()

        val fields = parsed.mapNotNull { (key, messages) ->
            val field = when (key) {
                "name" -> Field.NAME
                "email" -> Field.EMAIL
                "password" -> Field.PASSWORD
                "password_confirmation" -> Field.CONFIRMATION
                "accept_privacy" -> Field.PRIVACY
                else -> null
            }
            val message = messages.firstOrNull()
            if (field != null && message != null) field to message else null
        }.toMap()

        return if (fields.isEmpty()) RegisterResult.ServerProblem else RegisterResult.Invalid(fields)
    }
}
