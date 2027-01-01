package com.climora.app.data.repository

import android.content.Context
import androidx.core.content.edit
import com.climora.app.domain.AccountState

interface AccountStateStore {
    fun read(): AccountState
    fun write(state: AccountState)
    fun clear()
}

/** Non-secret flags only. The token lives in the Keystore-backed TokenStore. */
class PreferencesAccountStateStore(context: Context) : AccountStateStore {
    private val preferences = context.getSharedPreferences("climora_account", Context.MODE_PRIVATE)

    override fun read() = AccountState(
        pendingVerification = preferences.getBoolean("pending_verification", false),
        expiresAt = preferences.getString("expires_at", null),
    )

    override fun write(state: AccountState) = preferences.edit {
        putBoolean("pending_verification", state.pendingVerification)
        putString("expires_at", state.expiresAt)
    }

    override fun clear() = preferences.edit { clear() }
}
