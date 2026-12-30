package com.climora.app.data.repository

import com.climora.app.data.security.TokenStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class SessionRepositoryTest {
    private class FakeTokenStore(private var token: String?) : TokenStore {
        override fun read() = token
        override fun write(token: String) {
            this.token = token
        }
        override fun clear() {
            token = null
        }
    }

    private fun repository(token: String?) =
        SessionRepository(FakeTokenStore(token), Dispatchers.Unconfined)

    @Test
    fun `signed in when a token is stored`() = runBlocking {
        assertTrue(repository("test-token").isSignedIn())
    }

    @Test
    fun `signed out when no token is stored`() = runBlocking {
        assertFalse(repository(null).isSignedIn())
    }
}
