package com.climora.app.ui.navigation

import androidx.annotation.DrawableRes
import androidx.annotation.StringRes
import com.climora.app.R

/** The five top-level destinations, in bottom bar order. */
enum class TopLevelDestination(
    val route: String,
    @StringRes val label: Int,
    @DrawableRes val icon: Int,
) {
    HOME("home", R.string.nav_home, R.drawable.ic_home),
    BRIEFING("briefing", R.string.nav_briefing, R.drawable.ic_briefing),
    ALERTS("alerts", R.string.nav_alerts, R.drawable.ic_alerts),
    ENVIRONMENT("environment", R.string.nav_environment, R.drawable.ic_environment),
    SETTINGS("settings", R.string.nav_settings, R.drawable.ic_settings),
}

const val AUTH_ROUTE = "auth"
const val SPLASH_ROUTE = "splash"
const val WELCOME_ROUTE = "welcome"
const val REGISTER_ROUTE = "register"
const val VERIFY_ROUTE = "verify_pending"
