package com.climora.app.ui.onboarding

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.systemBarsPadding
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.climora.app.R
import com.climora.app.domain.Start
import com.climora.app.ui.theme.ClimoraAccent
import com.climora.app.ui.theme.DeepTeal
import com.climora.app.ui.theme.SplashLeaf
import com.climora.app.ui.theme.White
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay

private const val MINIMUM_SPLASH_MILLIS = 1_200L

@Composable
fun SplashScreen(resolveStart: suspend () -> Start, onResolved: (Start) -> Unit) {
    val resolved by rememberUpdatedState(onResolved)
    LaunchedEffect(Unit) {
        coroutineScope {
            // A storage failure must not trap the user on the splash screen.
            val start = async { runCatching { resolveStart() }.getOrDefault(Start.WELCOME) }
            delay(MINIMUM_SPLASH_MILLIS)
            resolved(start.await())
        }
    }
    StatusBarIcons(dark = false)

    Box(Modifier.fillMaxSize().background(DeepTeal).testTag("splash")) {
        Canvas(Modifier.align(Alignment.BottomCenter).fillMaxWidth().height(120.dp)) {
            val base = Offset(size.width / 2, size.height)
            listOf(-1f, 1f).forEach { side ->
                val tip = Offset(base.x + side * size.width * 0.4f, size.height * 0.15f)
                val leaf = Path().apply {
                    moveTo(base.x, base.y)
                    quadraticTo(base.x + side * size.width * 0.08f, 0f, tip.x, tip.y)
                    quadraticTo(base.x + side * size.width * 0.34f, size.height, base.x, base.y)
                }
                drawPath(leaf, SplashLeaf, alpha = 0.55f)
            }
        }
        Column(
            modifier = Modifier.fillMaxSize().systemBarsPadding().padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Spacer(Modifier.weight(1f))
            Image(
                painterResource(R.drawable.climora_symbol),
                contentDescription = null,
                modifier = Modifier.size(128.dp).entrance(rise = 32.dp),
            )
            Spacer(Modifier.height(20.dp))
            Text(
                stringResource(R.string.app_name),
                color = White,
                style = MaterialTheme.typography.displayLarge.copy(fontSize = 44.sp),
                modifier = Modifier.entrance(200),
            )
            Spacer(Modifier.height(12.dp))
            Text(
                stringResource(R.string.splash_tagline),
                color = White,
                style = MaterialTheme.typography.titleMedium,
                textAlign = TextAlign.Center,
                modifier = Modifier.entrance(320),
            )
            Spacer(Modifier.weight(1f))
            CircularProgressIndicator(
                modifier = Modifier.size(40.dp).entrance(450, rise = 0.dp),
                color = ClimoraAccent,
            )
            Spacer(Modifier.height(96.dp))
        }
    }
}
