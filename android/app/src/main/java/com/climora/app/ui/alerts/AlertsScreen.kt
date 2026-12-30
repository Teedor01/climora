package com.climora.app.ui.alerts

import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import com.climora.app.R
import com.climora.app.ui.components.ScreenColumn

@Composable
fun AlertsScreen(modifier: Modifier = Modifier) {
    ScreenColumn(title = stringResource(R.string.alerts_title), modifier = modifier) {
        Text(stringResource(R.string.alerts_description))
    }
}
