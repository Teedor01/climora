package com.climora.app.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import com.climora.app.R
import com.climora.app.ui.theme.ClimoraSizes
import com.climora.app.ui.theme.ClimoraSpacing
import com.climora.app.ui.theme.statusColors

/** Standard container for a group of related content. */
@Composable
fun ClimoraCard(
    modifier: Modifier = Modifier,
    content: @Composable ColumnScope.() -> Unit,
) {
    Card(
        modifier = modifier.fillMaxWidth(),
        shape = MaterialTheme.shapes.medium,
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface,
            contentColor = MaterialTheme.colorScheme.onSurface,
        ),
        border = BorderStroke(ClimoraSizes.border, MaterialTheme.colorScheme.outlineVariant),
    ) {
        Column(
            modifier = Modifier.padding(ClimoraSpacing.cardPadding),
            verticalArrangement = Arrangement.spacedBy(ClimoraSpacing.xs),
            content = content,
        )
    }
}

/** Title of a group of content, with an optional text action. */
@Composable
fun SectionHeader(
    title: String,
    modifier: Modifier = Modifier,
    actionLabel: String? = null,
    onAction: (() -> Unit)? = null,
) {
    Row(
        modifier = modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(ClimoraSpacing.xs),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            text = title,
            style = MaterialTheme.typography.titleLarge,
            modifier = Modifier
                .weight(1f)
                .semantics { heading() },
        )
        if (actionLabel != null && onAction != null) {
            TextButton(onClick = onAction) { Text(actionLabel) }
        }
    }
}

enum class StatusTone { SUCCESS, WARNING, ELEVATED, ERROR, INFO }

/** A status shown with an icon and words, never by colour alone. */
@Composable
fun StatusBadge(text: String, tone: StatusTone, modifier: Modifier = Modifier) {
    val colors = with(MaterialTheme.statusColors) {
        when (tone) {
            StatusTone.SUCCESS -> success
            StatusTone.WARNING -> warning
            StatusTone.ELEVATED -> elevated
            StatusTone.ERROR -> error
            StatusTone.INFO -> info
        }
    }
    val icon = when (tone) {
        StatusTone.SUCCESS -> R.drawable.ic_status_success
        StatusTone.INFO -> R.drawable.ic_status_info
        StatusTone.WARNING, StatusTone.ELEVATED, StatusTone.ERROR -> R.drawable.ic_status_warning
    }
    Surface(
        modifier = modifier,
        shape = MaterialTheme.shapes.small,
        color = colors.container,
        contentColor = colors.onContainer,
    ) {
        Row(
            modifier = Modifier.padding(
                horizontal = ClimoraSpacing.sm,
                vertical = ClimoraSpacing.xs,
            ),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                painter = painterResource(icon),
                contentDescription = null,
                modifier = Modifier.size(ClimoraSizes.iconSmall),
            )
            Spacer(Modifier.size(ClimoraSpacing.xs))
            Text(text = text, style = MaterialTheme.typography.labelLarge)
        }
    }
}
