package com.climora.app.data.repository

import com.climora.app.data.api.ApiClientFactory
import com.climora.app.data.api.AuthApi
import com.climora.app.data.security.TokenStore
import com.climora.app.domain.AccountState
import com.climora.app.domain.Field
import com.climora.app.domain.RegistrationInput
import com.climora.app.domain.Start
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.runBlocking
import mockwebserver3.MockResponse
import mockwebserver3.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/** Mocked server. These are not backend integration tests. */
class AuthRepositoryTest {
    private val server = MockWebServer()
    private val tokens = object : TokenStore {
        var value: String? = null
        override fun read() = value
        override fun write(token: String) { value = token }
        override fun clear() { value = null }
    }
    private val accounts = object : AccountStateStore {
        var value = AccountState(false, null)
        override fun read() = value
        override fun write(state: AccountState) { value = state }
        override fun clear() { value = AccountState(false, null) }
    }
    private val input = RegistrationInput("Ada", "ada@example.com", "longenough1", "longenough1", true)
    private lateinit var repository: AuthRepository

    @Before
    fun setUp() {
        server.start()
        val client = ApiClientFactory.okHttpClient("0.1.0 (1)") { null }
        val api = ApiClientFactory.retrofit(server.url("/api/v1/").toString(), client).create(AuthApi::class.java)
        repository = AuthRepository({ api }, tokens, accounts, Dispatchers.Unconfined)
    }

    @After
    fun tearDown() = server.close()

    private fun reply(code: Int, body: String) =
        server.enqueue(MockResponse.Builder().code(code).body(body).build())

    @Test
    fun successStoresTheTokenAndAwaitsVerification() = runBlocking {
        reply(201, """{"data":{"token":"1|abc","expires_at":"2027-03-31T12:00:00.000000Z","user":{"id":1,"name":"Ada","email":"ada@example.com","email_verified":false}}}""")

        assertEquals(RegisterResult.Success(Start.VERIFY_EMAIL), repository.register(input, "Pixel"))
        assertEquals("1|abc", tokens.value)
        val request = server.takeRequest()
        assertEquals("/api/v1/auth/register", request.url.encodedPath)
        val body = request.body!!.utf8()
        listOf("password_confirmation", "accept_privacy", "device_name").forEach {
            assertTrue(body.contains("\"$it\""))
        }
    }

    @Test
    fun laravelValidationErrorsMapToFields() = runBlocking {
        reply(422, """{"message":"x","errors":{"email":["The email has already been taken."]}}""")

        val result = repository.register(input, "Pixel") as RegisterResult.Invalid
        assertEquals("The email has already been taken.", result.errors[Field.EMAIL])
        assertNull(tokens.value)
    }

    @Test
    fun specificationErrorEnvelopeAlsoMaps() = runBlocking {
        reply(422, """{"error":{"code":"validation_failed","details":{"password":["Too short."]}}}""")

        val result = repository.register(input, "Pixel") as RegisterResult.Invalid
        assertEquals("Too short.", result.errors[Field.PASSWORD])
    }

    @Test
    fun throttlingAndServerFailuresAreDistinct() = runBlocking {
        reply(429, "{}")
        assertEquals(RegisterResult.TooManyAttempts, repository.register(input, "Pixel"))
        reply(500, "oops")
        assertEquals(RegisterResult.ServerProblem, repository.register(input, "Pixel"))
    }

    @Test
    fun unreachableServerIsReportedAsOffline() = runBlocking {
        server.close()
        assertEquals(RegisterResult.Offline, repository.register(input, "Pixel"))
    }
}
