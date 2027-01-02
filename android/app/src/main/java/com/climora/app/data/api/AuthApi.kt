package com.climora.app.data.api

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.POST

interface AuthApi {
    @POST("auth/register")
    suspend fun register(@Body body: RegisterRequest): Response<RegisterResponse>
}

@Serializable
class RegisterRequest(
    val name: String,
    val email: String,
    val password: String,
    @SerialName("password_confirmation") val passwordConfirmation: String,
    @SerialName("accept_privacy") val acceptPrivacy: Boolean,
    @SerialName("device_name") val deviceName: String,
)

@Serializable
class RegisterResponse(val data: Data) {
    @Serializable
    class Data(
        val token: String,
        @SerialName("expires_at") val expiresAt: String,
        val user: User,
    )

    @Serializable
    class User(@SerialName("email_verified") val emailVerified: Boolean)
}

/**
 * The backend branch returns Laravel's `{message, errors}`; the API specification says
 * `{error: {code, message, details}}`. Both are read until they are reconciled.
 */
@Serializable
class ApiError(val errors: Map<String, List<String>>? = null, val error: Envelope? = null) {
    @Serializable
    class Envelope(val details: kotlinx.serialization.json.JsonElement? = null)
}
