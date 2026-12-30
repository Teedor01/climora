package com.climora.app.ui.home

import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import com.climora.app.R
import com.climora.app.ui.components.ScreenColumn

@Composable
fun HomeScreen(modifier: Modifier = Modifier) {
    ScreenColumn(title = stringResource(R.string.home_title), modifier = modifier) {
        Text(stringResource(R.string.home_description))
    }
}
