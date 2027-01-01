package com.climora.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

/** Colours for one status tone. [accent] is safe for text and icons on the theme surface. */
@Immutable
data class ToneColors(
    val accent: Color,
    val container: Color,
    val onContainer: Color,
)

/** Semantic colours that Material 3 has no slot for. */
@Immutable
data class StatusColors(
    val success: ToneColors,
    val warning: ToneColors,
    val elevated: ToneColors,
    val error: ToneColors,
    val info: ToneColors,
)

internal val LightStatusColors = StatusColors(
    success = ToneColors(Color(0xFF17703A), Color(0xFFDCF5E3), Color(0xFF0B3D1C)),
    warning = ToneColors(Color(0xFF7A5600), Color(0xFFFFF1C2), Color(0xFF3D2B00)),
    elevated = ToneColors(Color(0xFF9A4600), Color(0xFFFFE2C7), Color(0xFF4A2000)),
    error = ToneColors(Color(0xFFB3261E), Color(0xFFFFDAD6), Color(0xFF410002)),
    info = ToneColors(Color(0xFF0A607F), Color(0xFFD3EEF8), Color(0xFF06344A)),
)

internal val DarkStatusColors = StatusColors(
    success = ToneColors(Color(0xFF6FD992), Color(0xFF12462A), Color(0xFFC9F2D6)),
    warning = ToneColors(Color(0xFFF4C95D), Color(0xFF4A3800), Color(0xFFFFEBB0)),
    elevated = ToneColors(Color(0xFFFFAE6B), Color(0xFF5C2E0A), Color(0xFFFFDCC2)),
    error = ToneColors(Color(0xFFFFB4AB), Color(0xFF7A1712), Color(0xFFFFDAD6)),
    info = ToneColors(Color(0xFF7FD0F0), Color(0xFF0D4258), Color(0xFFCDEEFB)),
)

internal val LocalStatusColors = staticCompositionLocalOf { LightStatusColors }

/** Read as `MaterialTheme.statusColors`, next to the other theme values. */
val MaterialTheme.statusColors: StatusColors
    @Composable
    @ReadOnlyComposable
    get() = LocalStatusColors.current
