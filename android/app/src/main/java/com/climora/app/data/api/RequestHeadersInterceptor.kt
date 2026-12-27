package com.climora.app.data.api

import okhttp3.Interceptor
import okhttp3.Response

/** Adds the headers that every Climora API request carries. */
class RequestHeadersInterceptor(
    private val appVersionHeader: String,
    private val tokenProvider: () -> String?,
) : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val request = chain.request().newBuilder()
            .header("Accept", "application/json")
            .header("X-App-Version", appVersionHeader)
        tokenProvider()?.let { request.header("Authorization", "Bearer $it") }
        return chain.proceed(request.build())
    }
}
