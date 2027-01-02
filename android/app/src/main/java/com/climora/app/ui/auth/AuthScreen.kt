package com.climora.app.ui.auth

import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import com.climora.app.R
import com.climora.app.ui.components.ScreenColumn

/** Placeholder for sign-in, which is a later task. */
@Composable
fun AuthScreen(onBack: () -> Unit, onRegister: () -> Unit, modifier: Modifier = Modifier) {
    ScreenColumn(title = stringResource(R.string.auth_sign_in_title), modifier = modifier) {
        Text(stringResource(R.string.auth_not_available))
        TextButton(onClick = onRegister) { Text(stringResource(R.string.auth_switch_to_register)) }
        Button(onClick = onBack) { Text(stringResource(R.string.action_back)) }
    }
}
