package com.climora.app.ui.catalog

import android.content.res.Configuration
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.tooling.preview.Preview
import com.climora.app.domain.Freshness
import com.climora.app.ui.components.ClimoraCard
import com.climora.app.ui.components.ClimoraPasswordField
import com.climora.app.ui.components.ClimoraPrimaryButton
import com.climora.app.ui.components.ClimoraSecondaryButton
import com.climora.app.ui.components.ClimoraTextField
import com.climora.app.ui.components.EmptyPanel
import com.climora.app.ui.components.ErrorPanel
import com.climora.app.ui.components.LoadingPanel
import com.climora.app.ui.components.SectionHeader
import com.climora.app.ui.components.StatusBadge
import com.climora.app.ui.components.StatusTone
import com.climora.app.ui.components.WeatherInfoCard
import com.climora.app.ui.components.WeatherMetric
import com.climora.app.ui.components.WeatherStatus
import com.climora.app.ui.theme.ClimoraAccent
import com.climora.app.ui.theme.ClimoraSizes
import com.climora.app.ui.theme.ClimoraSpacing
import com.climora.app.ui.theme.ClimoraTheme
import com.climora.app.ui.theme.statusColors

// Component demonstration. Debug source set only: it is not part of staging or release builds,
// and no navigation route leads to it. All values shown here are sample data.

@Preview(name = "Light", showBackground = true, widthDp = 380)
@Preview(
    name = "Dark",
    showBackground = true,
    widthDp = 380,
    uiMode = Configuration.UI_MODE_NIGHT_YES,
)
private annotation class ThemePreviews

@Composable
private fun CatalogPage(title: String, content: @Composable () -> Unit) {
    ClimoraTheme {
        Surface(color = MaterialTheme.colorScheme.background) {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(ClimoraSpacing.screenPadding),
                verticalArrangement = Arrangement.spacedBy(ClimoraSpacing.componentSpacing),
            ) {
                SectionHeader(title)
                content()
            }
        }
    }
}

@ThemePreviews
@Composable
private fun ButtonsPreview() = CatalogPage("Buttons") {
    ClimoraPrimaryButton("Primary button", onClick = {})
    ClimoraPrimaryButton("Primary disabled", onClick = {}, enabled = false)
    ClimoraPrimaryButton("Primary loading", onClick = {}, loading = true)
    ClimoraSecondaryButton("Secondary button", onClick = {})
    ClimoraSecondaryButton("Secondary disabled", onClick = {}, enabled = false)
    ClimoraSecondaryButton("Secondary loading", onClick = {}, loading = true)
}

/** Run in interactive mode to see the focused state and the show password control. */
@ThemePreviews
@Composable
private fun InputsPreview() = CatalogPage("Text inputs") {
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("sample-only") }
    ClimoraTextField(email, { email = it }, label = "Email address")
    ClimoraTextField(
        value = "not-an-email",
        onValueChange = {},
        label = "Email address",
        errorMessage = "Enter a valid email address",
    )
    ClimoraTextField("Disabled value", {}, label = "Full name", enabled = false)
    ClimoraPasswordField(password, { password = it }, label = "Password")
}

@ThemePreviews
@Composable
private fun CardsPreview() = CatalogPage("Cards") {
    ClimoraCard {
        Text("Standard card", style = MaterialTheme.typography.titleMedium)
        HorizontalDivider()
        Text("Groups related content.")
    }
    Freshness.entries.forEach { freshness ->
        WeatherInfoCard(
            location = "Sample location",
            temperature = "28°C",
            condition = "Partly cloudy",
            updatedText = "Sample data, ${freshness.name.lowercase()} state",
            freshness = freshness,
            metrics = listOf(
                WeatherMetric("Feels like", "32°C"),
                WeatherMetric("Humidity", "68%"),
                WeatherMetric("UV index", "6"),
            ),
            status = WeatherStatus("Sample: caution", StatusTone.WARNING),
        )
    }
    SectionHeader("Section header", actionLabel = "See all", onAction = {})
    StatusTone.entries.forEach { tone ->
        StatusBadge("Status: ${tone.name.lowercase()}", tone)
    }
}

@ThemePreviews
@Composable
private fun StatesPreview() = CatalogPage("Loading, empty and error") {
    LoadingPanel(message = "Loading your environmental data")
    EmptyPanel(
        title = "No alerts to show",
        message = "This does not mean conditions are safe.",
        actionLabel = "Refresh",
        onAction = {},
    )
    ErrorPanel(
        title = "No internet connection",
        message = "Check your network and try again.",
        onRetry = {},
    )
}

@ThemePreviews
@Composable
private fun TypographyPreview() = CatalogPage("Typography") {
    val type = MaterialTheme.typography
    listOf(
        "Display large" to type.displayLarge,
        "Display medium" to type.displayMedium,
        "Display small" to type.displaySmall,
        "Headline large" to type.headlineLarge,
        "Headline medium: screen title" to type.headlineMedium,
        "Headline small" to type.headlineSmall,
        "Title large: section heading" to type.titleLarge,
        "Title medium" to type.titleMedium,
        "Title small" to type.titleSmall,
        "Body large" to type.bodyLarge,
        "Body medium" to type.bodyMedium,
        "Body small: caption" to type.bodySmall,
        "Label large: button" to type.labelLarge,
        "Label medium" to type.labelMedium,
        "Label small" to type.labelSmall,
    ).forEach { (name, style) -> Text(name, style = style) }
}

@ThemePreviews
@Composable
private fun ColoursPreview() = CatalogPage("Colours") {
    val scheme = MaterialTheme.colorScheme
    val status = MaterialTheme.statusColors
    listOf(
        "primary" to scheme.primary,
        "secondary" to scheme.secondary,
        "tertiary" to scheme.tertiary,
        "accent" to ClimoraAccent,
        "background" to scheme.background,
        "surface" to scheme.surface,
        "onSurface (text)" to scheme.onSurface,
        "onSurfaceVariant (supporting text)" to scheme.onSurfaceVariant,
        "outline (border)" to scheme.outline,
        "outlineVariant (divider)" to scheme.outlineVariant,
        "success" to status.success.accent,
        "warning" to status.warning.accent,
        "elevated" to status.elevated.accent,
        "error" to status.error.accent,
        "info" to status.info.accent,
    ).forEach { (name, colour) -> Swatch(name, colour) }
}

@Composable
private fun Swatch(name: String, colour: Color) {
    Row(
        horizontalArrangement = Arrangement.spacedBy(ClimoraSpacing.sm),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(
            Modifier
                .size(ClimoraSizes.minTouchTarget)
                .background(colour, MaterialTheme.shapes.small),
        )
        Text(name)
    }
}
