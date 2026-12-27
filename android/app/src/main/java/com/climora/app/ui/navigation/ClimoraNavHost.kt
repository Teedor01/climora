package com.climora.app.ui.navigation

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import com.climora.app.AppContainer
import com.climora.app.ui.alerts.AlertsScreen
import com.climora.app.ui.auth.AuthScreen
import com.climora.app.ui.briefing.BriefingScreen
import com.climora.app.ui.environment.EnvironmentScreen
import com.climora.app.ui.home.HomeScreen
import com.climora.app.ui.settings.SettingsScreen
import com.climora.app.ui.settings.SettingsViewModel

/** Maps routes to screens. Screens receive state and callbacks, never the NavController. */
@Composable
fun ClimoraNavHost(
    navController: NavHostController,
    container: AppContainer,
    modifier: Modifier = Modifier,
) {
    NavHost(
        navController = navController,
        // Home first: there is no account backend yet, so sign-in cannot gate the app.
        startDestination = TopLevelDestination.HOME.route,
        modifier = modifier,
    ) {
        composable(TopLevelDestination.HOME.route) { HomeScreen() }
        composable(TopLevelDestination.BRIEFING.route) { BriefingScreen() }
        composable(TopLevelDestination.ALERTS.route) { AlertsScreen() }
        composable(TopLevelDestination.ENVIRONMENT.route) { EnvironmentScreen() }
        composable(TopLevelDestination.SETTINGS.route) {
            val settings: SettingsViewModel = viewModel(
                factory = viewModelFactory {
                    initializer { SettingsViewModel(container.sessionRepository) }
                },
            )
            val signedIn by settings.signedIn.collectAsStateWithLifecycle()
            SettingsScreen(
                signedIn = signedIn,
                versionName = container.config.versionName,
                onRetry = settings::refresh,
                onOpenAuth = { navController.navigate(AUTH_ROUTE) { launchSingleTop = true } },
            )
        }
        composable(AUTH_ROUTE) { AuthScreen(onBack = { navController.popBackStack() }) }
    }
}
