package com.climora.app.data.security

import android.content.SharedPreferences
import java.security.InvalidKeyException
import java.util.Base64
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.SecretKeySpec
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Test

/**
 * Runs on the JVM with an in-memory AES key. The real Android Keystore is only
 * available on a device and is not covered here.
 */
class KeystoreTokenStoreTest {
    private val preferences = FakePreferences()
    private val key = FakeKey()
    private val store = KeystoreTokenStore(preferences, key)

    @Test
    fun `reads back the token it wrote`() {
        store.write("secret-token")

        assertEquals("secret-token", store.read())
    }

    @Test
    fun `does not store the token in plain text`() {
        store.write("secret-token")

        assertFalse(preferences.values.values.any { it.contains("secret-token") })
    }

    @Test
    fun `uses a new IV for every write`() {
        store.write("secret-token")
        val first = preferences.values.getValue(IV)
        store.write("secret-token")

        assertNotEquals(first, preferences.values.getValue(IV))
    }

    @Test
    fun `returns null when there is no token`() {
        assertNull(store.read())
    }

    @Test
    fun `clear removes the token`() {
        store.write("secret-token")

        store.clear()

        assertNull(store.read())
        assertEquals(emptyMap<String, String>(), preferences.values)
    }

    @Test
    fun `corrupted ciphertext signs the user out`() {
        store.write("secret-token")
        val bytes = Base64.getDecoder().decode(preferences.values.getValue(CIPHERTEXT))
        bytes[0] = (bytes[0].toInt() xor 1).toByte()
        preferences.values[CIPHERTEXT] = Base64.getEncoder().encodeToString(bytes)

        assertSignedOut()
    }

    @Test
    fun `ciphertext that is not base64 signs the user out`() {
        store.write("secret-token")
        preferences.values[CIPHERTEXT] = "%%%"

        assertSignedOut()
    }

    @Test
    fun `an IV of the wrong value signs the user out`() {
        store.write("secret-token")
        preferences.values[IV] = Base64.getEncoder().encodeToString(ByteArray(12))

        assertSignedOut()
    }

    @Test
    fun `an empty IV signs the user out`() {
        store.write("secret-token")
        preferences.values[IV] = ""

        assertSignedOut()
    }

    @Test
    fun `a replaced key signs the user out`() {
        store.write("secret-token")
        key.delete()

        assertSignedOut()
    }

    @Test
    fun `an invalidated key signs the user out`() {
        store.write("secret-token")
        key.invalidated = true

        assertSignedOut()
    }

    @Test
    fun `writing replaces an invalidated key`() {
        key.invalidated = true

        store.write("new-token")

        assertEquals("new-token", store.read())
    }

    @Test
    fun `writing replaces a key the cipher rejects`() {
        key.current = SecretKeySpec(ByteArray(3), "AES")

        store.write("new-token")

        assertEquals("new-token", store.read())
    }

    private fun assertSignedOut() {
        assertNull(store.read())
        assertEquals(emptyMap<String, String>(), preferences.values)
    }

    private companion object {
        const val IV = "token_iv"
        const val CIPHERTEXT = "token_ciphertext"
    }
}

private class FakeKey : TokenKey {
    var current: SecretKey? = null
    var invalidated = false

    override fun get(): SecretKey {
        if (invalidated) throw InvalidKeyException("invalidated")
        return current ?: KeyGenerator.getInstance("AES").apply { init(256) }.generateKey()
            .also { current = it }
    }

    override fun delete() {
        current = null
        invalidated = false
    }
}

/** Only the calls the store makes are implemented. */
private class FakePreferences : SharedPreferences {
    val values = mutableMapOf<String, String>()

    override fun getString(key: String?, defValue: String?): String? = values[key] ?: defValue

    override fun edit(): SharedPreferences.Editor = object : SharedPreferences.Editor {
        override fun putString(key: String?, value: String?) =
            apply { values[key!!] = value!! }

        override fun clear() = apply { values.clear() }

        override fun apply() = Unit

        override fun commit() = true

        override fun remove(key: String?) = apply { values.remove(key) }

        override fun putStringSet(key: String?, values: MutableSet<String>?) = unused()

        override fun putInt(key: String?, value: Int) = unused()

        override fun putLong(key: String?, value: Long) = unused()

        override fun putFloat(key: String?, value: Float) = unused()

        override fun putBoolean(key: String?, value: Boolean) = unused()
    }

    override fun getAll(): MutableMap<String, *> = unused()

    override fun getStringSet(key: String?, defValues: MutableSet<String>?) = unused()

    override fun getInt(key: String?, defValue: Int) = unused()

    override fun getLong(key: String?, defValue: Long) = unused()

    override fun getFloat(key: String?, defValue: Float) = unused()

    override fun getBoolean(key: String?, defValue: Boolean) = unused()

    override fun contains(key: String?) = key in values

    override fun registerOnSharedPreferenceChangeListener(
        listener: SharedPreferences.OnSharedPreferenceChangeListener?,
    ) = Unit

    override fun unregisterOnSharedPreferenceChangeListener(
        listener: SharedPreferences.OnSharedPreferenceChangeListener?,
    ) = Unit

    private fun unused(): Nothing = throw UnsupportedOperationException()
}
