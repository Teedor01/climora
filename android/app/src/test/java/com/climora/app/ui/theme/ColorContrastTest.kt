package com.climora.app.ui.theme

import androidx.compose.material3.ColorScheme
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import org.junit.Assert.assertTrue
import org.junit.Test

/** Guards the WCAG 2.1 contrast of the colour pairs the app relies on. */
class ColorContrastTest {

    private fun ratio(a: Color, b: Color): Float {
        val high = maxOf(a.luminance(), b.luminance())
        val low = minOf(a.luminance(), b.luminance())
        return (high + 0.05f) / (low + 0.05f)
    }

    private fun assertContrast(name: String, fg: Color, bg: Color, minimum: Float) {
        val actual = ratio(fg, bg)
        assertTrue("$name is $actual, needs $minimum", actual >= minimum)
    }

    private fun checkScheme(theme: String, c: ColorScheme, status: StatusColors) {
        listOf(
            "onPrimary" to (c.onPrimary to c.primary),
            "onPrimaryContainer" to (c.onPrimaryContainer to c.primaryContainer),
            "onSecondary" to (c.onSecondary to c.secondary),
            "onSecondaryContainer" to (c.onSecondaryContainer to c.secondaryContainer),
            "onTertiary" to (c.onTertiary to c.tertiary),
            "onTertiaryContainer" to (c.onTertiaryContainer to c.tertiaryContainer),
            "onBackground" to (c.onBackground to c.background),
            "onSurface" to (c.onSurface to c.surface),
            "onSurfaceVariant" to (c.onSurfaceVariant to c.surfaceVariant),
            "primary text" to (c.primary to c.surface),
            "onError" to (c.onError to c.error),
        ).forEach { (name, pair) -> assertContrast("$theme $name", pair.first, pair.second, 4.5f) }

        listOf(status.success, status.warning, status.elevated, status.error, status.info)
            .forEachIndexed { index, tone ->
                assertContrast("$theme tone $index badge", tone.onContainer, tone.container, 4.5f)
                assertContrast("$theme tone $index accent", tone.accent, c.surface, 4.5f)
                assertContrast("$theme tone $index on background", tone.accent, c.background, 4.5f)
            }

        // Input borders are non-text content: 3:1.
        assertContrast("$theme outline", c.outline, c.surface, 3f)
        assertContrast("$theme outline on background", c.outline, c.background, 3f)
    }

    @Test
    fun lightThemeMeetsContrast() = checkScheme("light", LightColors, LightStatusColors)

    @Test
    fun darkThemeMeetsContrast() = checkScheme("dark", DarkColors, DarkStatusColors)
}
