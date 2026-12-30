package com.climora.app.ui.settings

import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import com.climora.app.R
import com.climora.app.ui.components.ErrorPanel
import com.climora.app.ui.components.LoadingPanel
import com.climora.app.ui.components.ScreenColumn
import com.climora.app.ui.components.UiState

@Composable
fun SettingsScreen(
    signedIn: UiState<Boolean>,
    versionName: String,
    onRetry: () -> Unit,
    onOpenAuth: () -> Unit,
    modifier: Modifier = Modifier,
) {
    ScreenColumn(title = stringResource(R.string.settings_title), modifier = modifier) {
        when (signedIn) {
            UiState.Loading -> LoadingPanel()
            UiState.Error -> ErrorPanel(stringResource(R.string.settings_session_error), onRetry)
            is UiState.Content -> Text(
                stringResource(
                    if (signedIn.data) R.string.settings_signed_in else R.string.settings_signed_out,
                ),
            )
            // The session check has no empty, stale, expired or offline state.
            else -> Unit
        }
        Button(onClick = onOpenAuth) { Text(stringResource(R.string.settings_open_auth)) }
        Text(stringResource(R.string.settings_version, versionName))
    }
}
