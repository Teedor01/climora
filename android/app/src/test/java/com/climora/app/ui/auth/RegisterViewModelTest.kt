package com.climora.app.ui.auth

import com.climora.app.data.api.AuthApi
import com.climora.app.data.api.RegisterRequest
import com.climora.app.data.api.RegisterResponse
import com.climora.app.data.repository.AccountStateStore
import com.climora.app.data.repository.AuthRepository
import com.climora.app.data.security.TokenStore
import com.climora.app.domain.AccountState
import com.climora.app.domain.Field
import com.climora.app.domain.RegistrationInput
import java.io.IOException
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import retrofit2.Response

@OptIn(ExperimentalCoroutinesApi::class)
class RegisterViewModelTest {
    private val gate = CompletableDeferred<Unit>()
    private var calls = 0

    private val api = object : AuthApi {
        override suspend fun register(body: RegisterRequest): Response<RegisterResponse> {
            calls++
            gate.await()
            throw IOException("offline")
        }
    }
    private val tokens = object : TokenStore {
        override fun read(): String? = null
        override fun write(token: String) = Unit
        override fun clear() = Unit
    }
    private val accounts = object : AccountStateStore {
        override fun read() = AccountState(false, null)
        override fun write(state: AccountState) = Unit
        override fun clear() = Unit
    }

    @Before
    fun setUp() = Dispatchers.setMain(UnconfinedTestDispatcher())

    @After
    fun tearDown() = Dispatchers.resetMain()

    @Test
    fun secondSubmitIsIgnoredAndFailureKeepsTheInput() {
        val model = RegisterViewModel(
            AuthRepository({ api }, tokens, accounts, Dispatchers.Unconfined), "Pixel",
        )
        val input = RegistrationInput("Ada", "ada@example.com", "longenough1", "longenough1", true)
        model.edit(Field.NAME) { input }

        model.submit()
        model.submit()
        assertTrue(model.state.value.submitting)
        assertEquals(1, calls)

        gate.complete(Unit)
        assertFalse(model.state.value.submitting)
        assertEquals(FormError.OFFLINE, model.state.value.formError)
        assertEquals(input, model.state.value.input)
    }
}
