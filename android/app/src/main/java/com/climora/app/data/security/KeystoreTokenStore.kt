package com.climora.app.data.security

import android.content.Context
import android.content.SharedPreferences
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import androidx.core.content.edit
import java.security.GeneralSecurityException
import java.security.InvalidKeyException
import java.security.KeyStore
import java.util.Base64
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** The key that protects the token. */
interface TokenKey {
    /** Returns the existing key, creating it if there is none. */
    fun get(): SecretKey

    fun delete()
}

/**
 * Encrypts the token with an AES-GCM key held in the Android Keystore.
 * Only the IV and ciphertext are written to app-private preferences.
 */
class KeystoreTokenStore(
    private val preferences: SharedPreferences,
    private val key: TokenKey,
) : TokenStore {
    constructor(context: Context) : this(
        context.getSharedPreferences(FILE_NAME, Context.MODE_PRIVATE),
        AndroidKeystoreTokenKey(),
    )

    @Synchronized
    override fun read(): String? {
        val iv = preferences.getString(KEY_IV, null) ?: return null
        val ciphertext = preferences.getString(KEY_CIPHERTEXT, null) ?: return null
        return try {
            val cipher = Cipher.getInstance(TRANSFORMATION)
            cipher.init(Cipher.DECRYPT_MODE, key.get(), GCMParameterSpec(TAG_BITS, decode(iv)))
            String(cipher.doFinal(decode(ciphertext)), Charsets.UTF_8)
        } catch (_: GeneralSecurityException) {
            // The key is gone or the data is damaged. Treat the user as signed out.
            clear()
            null
        } catch (_: IllegalArgumentException) {
            clear()
            null
        }
    }

    @Synchronized
    override fun write(token: String) {
        val cipher = try {
            encryptor()
        } catch (_: InvalidKeyException) {
            // An invalidated key never works again. Replace it so the user can sign in.
            key.delete()
            encryptor()
        }
        val ciphertext = cipher.doFinal(token.toByteArray(Charsets.UTF_8))
        preferences.edit {
            putString(KEY_IV, encode(cipher.iv))
            putString(KEY_CIPHERTEXT, encode(ciphertext))
        }
    }

    @Synchronized
    override fun clear() {
        preferences.edit { clear() }
    }

    // A new instance each time: a cipher whose init failed cannot be reused.
    private fun encryptor() =
        Cipher.getInstance(TRANSFORMATION).apply { init(Cipher.ENCRYPT_MODE, key.get()) }

    private fun encode(bytes: ByteArray) = Base64.getEncoder().encodeToString(bytes)

    private fun decode(value: String) = Base64.getDecoder().decode(value)

    private companion object {
        const val FILE_NAME = "climora_secure"
        const val KEY_IV = "token_iv"
        const val KEY_CIPHERTEXT = "token_ciphertext"
        const val TRANSFORMATION = "AES/GCM/NoPadding"
        const val TAG_BITS = 128
    }
}

private class AndroidKeystoreTokenKey : TokenKey {
    override fun get(): SecretKey {
        (keyStore().getKey(KEY_ALIAS, null) as? SecretKey)?.let { return it }

        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, PROVIDER)
        generator.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT,
            )
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setKeySize(256)
                .build(),
        )
        return generator.generateKey()
    }

    override fun delete() = keyStore().deleteEntry(KEY_ALIAS)

    private fun keyStore() = KeyStore.getInstance(PROVIDER).apply { load(null) }

    private companion object {
        const val KEY_ALIAS = "climora_token_key"
        const val PROVIDER = "AndroidKeyStore"
    }
}
