package com.climora.app.data.repository

import com.climora.app.data.security.TokenStore
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class SessionRepository(
    private val tokenStore: TokenStore,
    private val ioDispatcher: CoroutineDispatcher = Dispatchers.IO,
) {
    /** True when a token is stored. It says nothing about whether the server still accepts it. */
    suspend fun isSignedIn(): Boolean = withContext(ioDispatcher) { tokenStore.read() != null }
}
