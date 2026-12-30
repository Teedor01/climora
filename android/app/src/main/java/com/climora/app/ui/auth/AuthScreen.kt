package com.climora.app.ui.auth

import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import com.climora.app.R
import com.climora.app.ui.components.ScreenColumn

/** Entry point for sign-in and registration. No credentials are collected yet. */
@Composable
fun AuthScreen(onBack: () -> Unit, modifier: Modifier = Modifier) {
    var registering by rememberSaveable { mutableStateOf(false) }

    ScreenColumn(
        title = stringResource(
            if (registering) R.string.auth_register_title else R.string.auth_sign_in_title,
        ),
        modifier = modifier,
    ) {
        Text(stringResource(R.string.auth_not_available))
        TextButton(onClick = { registering = !registering }) {
            Text(
                stringResource(
                    if (registering) R.string.auth_switch_to_sign_in
                    else R.string.auth_switch_to_register,
                ),
            )
        }
        Button(onClick = onBack) { Text(stringResource(R.string.action_back)) }
    }
}
