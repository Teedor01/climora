package com.climora.app.ui.onboarding

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.foundation.layout.systemBarsPadding
import com.climora.app.R
import com.climora.app.ui.components.ScreenColumn

/** Temporary holding state. The six-digit verification screen (OD-20) is a later task. */
@Composable
fun PendingVerificationScreen(onDiscard: () -> Unit) {
    StatusBarIcons(dark = MaterialTheme.colorScheme.background.red > 0.5f)
    ScreenColumn(
        title = stringResource(R.string.pending_title),
        modifier = Modifier.systemBarsPadding().testTag("pending_verification"),
    ) {
        Text(stringResource(R.string.pending_body))
        TextButton(onClick = onDiscard) { Text(stringResource(R.string.pending_discard)) }
    }
}
