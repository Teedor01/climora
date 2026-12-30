package com.climora.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.climora.app.ui.navigation.ClimoraApp
import com.climora.app.ui.theme.ClimoraTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val container = (application as ClimoraApplication).container
        setContent {
            ClimoraTheme {
                ClimoraApp(container)
            }
        }
    }
}
