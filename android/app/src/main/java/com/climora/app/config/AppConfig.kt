package com.climora.app.config

import com.climora.app.BuildConfig

/** Values that differ per build variant. Read them from here, not from BuildConfig directly. */
data class AppConfig(
    val apiBaseUrl: String,
    val versionName: String,
    val versionCode: Int,
) {
    /** Format defined by the API specification: `<name> (<code>)`. */
    val appVersionHeader: String get() = "$versionName ($versionCode)"

    companion object {
        fun fromBuildConfig() = AppConfig(
            apiBaseUrl = BuildConfig.API_BASE_URL,
            versionName = BuildConfig.VERSION_NAME,
            versionCode = BuildConfig.VERSION_CODE,
        )
    }
}
