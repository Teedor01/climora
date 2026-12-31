package com.climora.app.ui.components

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.semantics
import com.climora.app.R
import com.climora.app.domain.Freshness
import com.climora.app.ui.theme.ClimoraSpacing

/** One labelled reading, already formatted for display, for example "Humidity" and "68%". */
@Immutable
data class WeatherMetric(val label: String, val value: String)

@Immutable
data class WeatherStatus(val text: String, val tone: StatusTone)

/**
 * Current conditions for one place. It formats and computes nothing.
 *
 * [updatedText] is always shown, so the age of the data is visible. Stale data carries a notice.
 * Expired data carries a stronger notice and its [status] is hidden, because an old assessment
 * must not be read as current.
 */
@Composable
fun WeatherInfoCard(
    location: String,
    temperature: String,
    condition: String,
    updatedText: String,
    freshness: Freshness,
    modifier: Modifier = Modifier,
    metrics: List<WeatherMetric> = emptyList(),
    status: WeatherStatus? = null,
) {
    ClimoraCard(modifier = modifier) {
        Text(text = location, style = MaterialTheme.typography.titleMedium)
        Column(Modifier.semantics(mergeDescendants = true) {}) {
            Text(text = temperature, style = MaterialTheme.typography.displayMedium)
            Text(text = condition, style = MaterialTheme.typography.bodyLarge)
        }
        when (freshness) {
            Freshness.FRESH -> Unit
            Freshness.STALE ->
                StatusBadge(stringResource(R.string.weather_stale), StatusTone.WARNING)
            Freshness.EXPIRED ->
                StatusBadge(stringResource(R.string.weather_expired), StatusTone.ERROR)
        }
        if (status != null && freshness != Freshness.EXPIRED) {
            StatusBadge(status.text, status.tone)
        }
        metrics.chunked(2).forEach { pair ->
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(ClimoraSpacing.md),
            ) {
                pair.forEach { metric ->
                    Column(
                        Modifier
                            .weight(1f)
                            .semantics(mergeDescendants = true) {},
                    ) {
                        Text(text = metric.value, style = MaterialTheme.typography.titleMedium)
                        Text(
                            text = metric.label,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                if (pair.size == 1) Spacer(Modifier.weight(1f))
            }
        }
        Text(
            text = updatedText,
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}
