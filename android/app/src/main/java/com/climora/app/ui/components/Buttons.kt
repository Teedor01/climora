package com.climora.app.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.style.TextAlign
import com.climora.app.R
import com.climora.app.ui.theme.ClimoraAccent
import com.climora.app.ui.theme.ClimoraSizes
import com.climora.app.ui.theme.ClimoraSpacing

/** The main action on a screen. It ignores taps while [loading]. */
@Composable
fun ClimoraPrimaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    loading: Boolean = false,
) {
    val loadingDescription = stringResource(R.string.state_loading)
    Button(
        onClick = onClick,
        modifier = modifier
            .heightIn(min = ClimoraSizes.buttonMinHeight)
            .loadingState(loading, loadingDescription),
        enabled = enabled && !loading,
        shape = CircleShape,
    ) {
        ButtonContent(text, loading)
    }
}

/** A lower-emphasis action, outlined in the brand accent. */
@Composable
fun ClimoraSecondaryButton(
    text: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true,
    loading: Boolean = false,
) {
    val active = enabled && !loading
    val loadingDescription = stringResource(R.string.state_loading)
    OutlinedButton(
        onClick = onClick,
        modifier = modifier
            .heightIn(min = ClimoraSizes.buttonMinHeight)
            .loadingState(loading, loadingDescription),
        enabled = active,
        shape = CircleShape,
        border = BorderStroke(
            ClimoraSizes.border,
            if (active) ClimoraAccent else MaterialTheme.colorScheme.outlineVariant,
        ),
    ) {
        ButtonContent(text, loading)
    }
}

private fun Modifier.loadingState(loading: Boolean, description: String): Modifier =
    if (loading) semantics { stateDescription = description } else this

@Composable
private fun ButtonContent(text: String, loading: Boolean) {
    Row(
        horizontalArrangement = Arrangement.spacedBy(ClimoraSpacing.xs),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (loading) {
            CircularProgressIndicator(
                modifier = Modifier.size(ClimoraSizes.spinnerSmall),
                color = LocalContentColor.current,
                strokeWidth = ClimoraSizes.spinnerStroke,
            )
        }
        Text(text = text, textAlign = TextAlign.Center)
    }
}
