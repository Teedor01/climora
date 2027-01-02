package com.climora.app.ui.navigation

import android.os.Build
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.rememberCoroutineScope
import com.climora.app.domain.Start
import com.climora.app.ui.auth.RegisterScreen
import com.climora.app.ui.auth.RegisterViewModel
import com.climora.app.ui.onboarding.PendingVerificationScreen
import com.climora.app.ui.onboarding.SplashScreen
import com.climora.app.ui.onboarding.WelcomeScreen
import kotlinx.coroutines.launch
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
    val scope = rememberCoroutineScope()

    // Replaces the whole back stack, so Back never returns to onboarding.
    fun replaceWith(route: String) = navController.navigate(route) {
        popUpTo(navController.graph.id) { inclusive = true }
        launchSingleTop = true
    }
    fun routeFor(start: Start) = when (start) {
        Start.WELCOME -> WELCOME_ROUTE
        Start.VERIFY_EMAIL -> VERIFY_ROUTE
        Start.HOME -> TopLevelDestination.HOME.route
    }

    NavHost(
        navController = navController,
        startDestination = SPLASH_ROUTE,
        enterTransition = { fadeIn(tween(350)) },
        exitTransition = { fadeOut(tween(250)) },
        modifier = modifier,
    ) {
        composable(SPLASH_ROUTE) {
            SplashScreen(
                resolveStart = container.authRepository::startDestination,
                onResolved = { replaceWith(routeFor(it)) },
            )
        }
        composable(WELCOME_ROUTE) {
            WelcomeScreen(
                onGetStarted = { navController.navigate(REGISTER_ROUTE) { launchSingleTop = true } },
            )
        }
        composable(REGISTER_ROUTE) {
            val register: RegisterViewModel = viewModel(
                factory = viewModelFactory {
                    initializer { RegisterViewModel(container.authRepository, Build.MODEL ?: "Android") }
                },
            )
            val state by register.state.collectAsStateWithLifecycle()
            LaunchedEffect(state.done) { state.done?.let { replaceWith(routeFor(it)) } }
            RegisterScreen(
                state = state,
                onEdit = register::edit,
                onSubmit = register::submit,
                onLogin = { navController.navigate(AUTH_ROUTE) { launchSingleTop = true } },
            )
        }
        composable(VERIFY_ROUTE) {
            PendingVerificationScreen(
                onDiscard = {
                    scope.launch {
                        container.authRepository.discardSession()
                        replaceWith(WELCOME_ROUTE)
                    }
                },
            )
        }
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
        composable(AUTH_ROUTE) {
            AuthScreen(
                onBack = { navController.popBackStack() },
                onRegister = { navController.navigate(REGISTER_ROUTE) { launchSingleTop = true } },
            )
        }
    }
}
