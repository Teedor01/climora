package com.climora.app

import android.app.Application

class ClimoraApplication : Application() {
    val container: AppContainer by lazy { AppContainer(this) }
}
