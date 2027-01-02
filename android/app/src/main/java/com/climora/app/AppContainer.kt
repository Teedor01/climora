package com.climora.app

import android.content.Context
import com.climora.app.config.AppConfig
import com.climora.app.data.api.ApiClientFactory
import com.climora.app.data.api.AuthApi
import com.climora.app.data.repository.AuthRepository
import com.climora.app.data.repository.PreferencesAccountStateStore
import com.climora.app.data.repository.SessionRepository
import com.climora.app.data.security.KeystoreTokenStore
import com.climora.app.data.security.TokenStore
import retrofit2.Retrofit

/** Manual constructor wiring. No dependency injection framework is selected (ADR-12). */
class AppContainer(context: Context) {
    val config: AppConfig = AppConfig.fromBuildConfig()

    private val tokenStore: TokenStore = KeystoreTokenStore(context.applicationContext)

    val sessionRepository = SessionRepository(tokenStore)

    /** Built on first use. No service interfaces exist until endpoints are implemented. */
    val retrofit: Retrofit by lazy {
        val client = ApiClientFactory.okHttpClient(config.appVersionHeader, tokenStore::read)
        ApiClientFactory.retrofit(config.apiBaseUrl, client)
    }

    val authRepository = AuthRepository(
        api = { retrofit.create(AuthApi::class.java) },
        tokenStore = tokenStore,
        accountStore = PreferencesAccountStateStore(context.applicationContext),
    )
}
