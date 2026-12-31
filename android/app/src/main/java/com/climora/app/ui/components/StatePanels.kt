package com.climora.app.ui.components

import androidx.annotation.DrawableRes
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import com.climora.app.R
import com.climora.app.ui.theme.ClimoraSizes
import com.climora.app.ui.theme.ClimoraSpacing

/** Loading indicator with an optional visible [message]. */
@Composable
fun LoadingPanel(modifier: Modifier = Modifier, message: String? = null) {
    val description = stringResource(R.string.state_loading)
    Column(
        modifier = modifier
            .fillMaxWidth()
            .padding(ClimoraSpacing.lg),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(ClimoraSpacing.md),
    ) {
        CircularProgressIndicator(
            modifier = Modifier
                .size(ClimoraSizes.spinnerLarge)
                .semantics { contentDescription = description },
        )
        if (message != null) Text(text = message, textAlign = TextAlign.Center)
    }
}

/** Nothing to show yet. An action appears only when both its label and callback are given. */
@Composable
fun EmptyPanel(
    title: String,
    message: String,
    modifier: Modifier = Modifier,
    actionLabel: String? = null,
    onAction: (() -> Unit)? = null,
) {
    MessagePanel(
        icon = R.drawable.ic_status_info,
        iconTint = MaterialTheme.colorScheme.secondary,
        title = title,
        message = message,
        modifier = modifier,
    ) {
        if (actionLabel != null && onAction != null) {
            ClimoraSecondaryButton(text = actionLabel, onClick = onAction)
        }
    }
}

/** Something failed. Always offers a retry. */
@Composable
fun ErrorPanel(
    message: String,
    onRetry: () -> Unit,
    modifier: Modifier = Modifier,
    title: String? = null,
    retrying: Boolean = false,
) {
    MessagePanel(
        icon = R.drawable.ic_status_warning,
        iconTint = MaterialTheme.colorScheme.error,
        title = title,
        message = message,
        modifier = modifier,
    ) {
        ClimoraPrimaryButton(
            text = stringResource(R.string.action_retry),
            onClick = onRetry,
            loading = retrying,
        )
    }
}

@Composable
private fun MessagePanel(
    @DrawableRes icon: Int,
    iconTint: Color,
    title: String?,
    message: String,
    modifier: Modifier = Modifier,
    action: @Composable () -> Unit,
) {
    Column(
        modifier = modifier
            .fillMaxWidth()
            .padding(ClimoraSpacing.lg),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(ClimoraSpacing.sm),
    ) {
        Icon(
            painter = painterResource(icon),
            contentDescription = null,
            modifier = Modifier.size(ClimoraSizes.iconLarge),
            tint = iconTint,
        )
        if (title != null) {
            Text(
                text = title,
                style = MaterialTheme.typography.titleLarge,
                textAlign = TextAlign.Center,
            )
        }
        Text(text = message, textAlign = TextAlign.Center)
        action()
    }
}
