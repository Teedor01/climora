package com.climora.app.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color

internal val LightColors = lightColorScheme(
    primary = DeepTeal,
    onPrimary = White,
    primaryContainer = LightPrimaryContainer,
    onPrimaryContainer = LightOnPrimaryContainer,
    inversePrimary = Aqua,
    secondary = LightSecondary,
    onSecondary = White,
    secondaryContainer = LightSecondaryContainer,
    onSecondaryContainer = LightOnPrimaryContainer,
    tertiary = LightTertiary,
    onTertiary = White,
    tertiaryContainer = LightTertiaryContainer,
    onTertiaryContainer = LightOnTertiaryContainer,
    background = LightBackground,
    onBackground = LightOnSurface,
    surface = White,
    onSurface = LightOnSurface,
    surfaceVariant = LightSurfaceVariant,
    onSurfaceVariant = LightOnSurfaceVariant,
    surfaceTint = DeepTeal,
    inverseSurface = DeepTeal,
    inverseOnSurface = White,
    error = LightStatusColors.error.accent,
    onError = White,
    errorContainer = LightStatusColors.error.container,
    onErrorContainer = LightStatusColors.error.onContainer,
    outline = LightOutline,
    outlineVariant = LightDivider,
    scrim = Color.Black,
    surfaceBright = White,
    surfaceDim = LightSurfaceDim,
    surfaceContainerLowest = White,
    surfaceContainerLow = LightSurfaceLow,
    surfaceContainer = LightSurfaceMid,
    surfaceContainerHigh = LightSurfaceHigh,
    surfaceContainerHighest = LightSurfaceVariant,
)

internal val DarkColors = darkColorScheme(
    primary = Aqua,
    onPrimary = DarkOnPrimary,
    primaryContainer = DarkPrimaryContainer,
    onPrimaryContainer = DarkOnPrimaryContainer,
    inversePrimary = DeepTeal,
    secondary = DarkSecondary,
    onSecondary = DarkOnPrimary,
    secondaryContainer = DarkSecondaryContainer,
    onSecondaryContainer = DarkOnPrimaryContainer,
    tertiary = Amber,
    onTertiary = LightOnTertiaryContainer,
    tertiaryContainer = DarkTertiaryContainer,
    onTertiaryContainer = DarkOnTertiaryContainer,
    background = DarkBackground,
    onBackground = DarkOnSurface,
    surface = DarkSurface,
    onSurface = DarkOnSurface,
    surfaceVariant = DarkSurfaceVariant,
    onSurfaceVariant = DarkOnSurfaceVariant,
    surfaceTint = Aqua,
    inverseSurface = DarkOnSurface,
    inverseOnSurface = DeepTeal,
    error = DarkStatusColors.error.accent,
    onError = LightStatusColors.error.onContainer,
    errorContainer = DarkStatusColors.error.container,
    onErrorContainer = DarkStatusColors.error.onContainer,
    outline = DarkOutline,
    outlineVariant = DarkDivider,
    scrim = Color.Black,
    surfaceBright = DarkSurfaceBright,
    surfaceDim = DarkBackground,
    surfaceContainerLowest = DarkSurfaceLowest,
    surfaceContainerLow = DarkSurfaceLow,
    surfaceContainer = DarkSurfaceMid,
    surfaceContainerHigh = DeepTeal,
    surfaceContainerHighest = DarkSurfaceHighest,
)

/** The Climora theme. Follows the system light or dark setting unless [darkTheme] is given. */
@Composable
fun ClimoraTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    CompositionLocalProvider(
        LocalStatusColors provides if (darkTheme) DarkStatusColors else LightStatusColors,
    ) {
        MaterialTheme(
            colorScheme = if (darkTheme) DarkColors else LightColors,
            typography = ClimoraTypography,
            shapes = ClimoraShapes,
            content = content,
        )
    }
}
