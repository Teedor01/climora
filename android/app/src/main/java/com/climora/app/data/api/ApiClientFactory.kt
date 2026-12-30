package com.climora.app.data.api

import java.util.concurrent.TimeUnit
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

object ApiClientFactory {
    /** Unknown fields are ignored so additive API changes do not break installed apps. */
    val json = Json { ignoreUnknownKeys = true }

    fun okHttpClient(appVersionHeader: String, tokenProvider: () -> String?): OkHttpClient =
        OkHttpClient.Builder()
            .connectTimeout(3, TimeUnit.SECONDS)
            .callTimeout(10, TimeUnit.SECONDS)
            // Only GET may be retried, once. That policy arrives with the first endpoint.
            .retryOnConnectionFailure(false)
            .followSslRedirects(false)
            .addInterceptor(RequestHeadersInterceptor(appVersionHeader, tokenProvider))
            .build()

    fun retrofit(baseUrl: String, client: OkHttpClient): Retrofit =
        Retrofit.Builder()
            .baseUrl(baseUrl)
            .client(client)
            .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
            .build()
}
