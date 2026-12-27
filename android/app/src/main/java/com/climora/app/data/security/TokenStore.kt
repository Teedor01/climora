package com.climora.app.data.security

/** Storage for the API token. Calls may block, so do not use them on the main thread. */
interface TokenStore {
    fun read(): String?
    fun write(token: String)
    fun clear()
}
