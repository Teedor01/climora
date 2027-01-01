package com.climora.app.ui.onboarding

import androidx.activity.compose.BackHandler
import androidx.annotation.StringRes
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.PagerState
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.material3.TextButton
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import kotlinx.coroutines.launch
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.climora.app.R
import com.climora.app.ui.theme.LeafDark
import com.climora.app.ui.theme.LeafLight
import com.climora.app.ui.theme.SkyBottom
import com.climora.app.ui.theme.SkyTop
import com.climora.app.ui.theme.TowerFar
import com.climora.app.ui.theme.TowerNear

private class Slide(@StringRes val heading: Int, @StringRes val body: Int)

private val slides = listOf(
    Slide(R.string.welcome_heading, R.string.welcome_body),
    Slide(R.string.welcome_heading_alerts, R.string.welcome_body_alerts),
    Slide(R.string.welcome_heading_safety, R.string.welcome_body_safety),
)

@Composable
fun WelcomeScreen(onGetStarted: () -> Unit) {
    // The pager state is saveable, so the slide survives rotation and returning from registration.
    val pager = rememberPagerState { slides.size }
    val scope = rememberCoroutineScope()
    // Based on targetPage so that quick repeated taps move one slide each and stay in range.
    fun move(step: Int) {
        val page = (pager.targetPage + step).coerceIn(0, slides.lastIndex)
        scope.launch { pager.animateScrollToPage(page) }
    }
    // On the first slide this is disabled and Back leaves the app as usual.
    BackHandler(enabled = pager.currentPage > 0) { move(-1) }
    StatusBarIcons(dark = true)

    Column(
        modifier = Modifier.fillMaxSize().background(MaterialTheme.colorScheme.surface),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        HorizontalPager(state = pager, modifier = Modifier.weight(1f).testTag("welcome_pager")) { page ->
            SlideContent(slides[page])
        }
        Controls(
            pager = pager,
            onBack = { move(-1) },
            onNext = { move(1) },
            onGetStarted = onGetStarted,
        )
    }
}

@Composable
private fun SlideContent(slide: Slide) {
    val surface = MaterialTheme.colorScheme.surface
    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box(Modifier.fillMaxWidth().height(300.dp)) {
            Skyline(Modifier.fillMaxSize())
            // The white sheet rises into a rounded bump that holds the logo.
            Canvas(Modifier.fillMaxSize()) {
                val w = size.width
                val h = size.height
                val shoulder = h - 40.dp.toPx()
                val crown = h - 100.dp.toPx()
                val sheet = Path().apply {
                    moveTo(0f, shoulder)
                    quadraticTo(w * 0.18f, shoulder - 8.dp.toPx(), w * 0.3f, shoulder)
                    cubicTo(w * 0.34f, crown, w * 0.66f, crown, w * 0.7f, shoulder)
                    quadraticTo(w * 0.82f, shoulder - 8.dp.toPx(), w, shoulder)
                    lineTo(w, h + 1f)
                    lineTo(0f, h + 1f)
                    close()
                }
                drawPath(sheet, surface)
            }
            Image(
                painterResource(R.drawable.climora_symbol),
                contentDescription = stringResource(R.string.app_name),
                modifier = Modifier.align(Alignment.BottomCenter).size(92.dp).entrance(80),
            )
        }
        Column(
            modifier = Modifier.widthIn(max = 420.dp).padding(horizontal = 24.dp, vertical = 20.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(20.dp),
        ) {
            Text(
                stringResource(slide.heading),
                style = MaterialTheme.typography.titleLarge,
                color = MaterialTheme.colorScheme.onSurface,
                textAlign = TextAlign.Center,
                modifier = Modifier.entrance(160),
            )
            HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
            Text(
                stringResource(slide.body),
                style = MaterialTheme.typography.bodyLarge,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                textAlign = TextAlign.Center,
                modifier = Modifier.entrance(240),
            )
        }
    }
}

@Composable
private fun Controls(pager: PagerState, onBack: () -> Unit, onNext: () -> Unit, onGetStarted: () -> Unit) {
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val scale by animateFloatAsState(if (pressed) 0.96f else 1f, label = "press")
    val isLast = pager.currentPage == slides.lastIndex
    val position = stringResource(R.string.welcome_position, pager.currentPage + 1, slides.size)

    Column(
        modifier = Modifier.widthIn(max = 420.dp).navigationBarsPadding()
            .padding(horizontal = 24.dp, vertical = 8.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Button(
            onClick = if (isLast) onGetStarted else onNext,
            interactionSource = interaction,
            shape = CircleShape,
            modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp).entrance(320)
                .graphicsLayer { scaleX = scale; scaleY = scale }
                .testTag("welcome_primary"),
        ) {
            Text(stringResource(if (isLast) R.string.welcome_get_started else R.string.welcome_next))
            Icon(
                painterResource(R.drawable.ic_arrow_forward),
                contentDescription = null,
                modifier = Modifier.padding(start = 8.dp).size(20.dp),
            )
        }
        Box(Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
            // Not shown on the first slide. The row keeps its height so nothing jumps.
            if (pager.currentPage > 0) {
                TextButton(onClick = onBack, modifier = Modifier.align(Alignment.CenterStart)) {
                    Text(stringResource(R.string.action_back))
                }
            }
            Row(
                modifier = Modifier.align(Alignment.Center).semantics { contentDescription = position },
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                val colour = MaterialTheme.colorScheme.secondary
                repeat(slides.size) { index ->
                    val alpha by animateFloatAsState(if (index == pager.currentPage) 1f else 0.3f, label = "dot")
                    Canvas(Modifier.size(8.dp)) { drawCircle(colour, alpha = alpha) }
                }
            }
        }
    }
}

/** Vector stand-in for the city photograph until the original artwork is supplied. */
@Composable
private fun Skyline(modifier: Modifier) {
    Canvas(modifier) {
        val w = size.width
        val h = size.height
        drawRect(Brush.verticalGradient(listOf(SkyTop, SkyBottom)))
        // x, width and height as fractions of the canvas.
        listOf(
            Triple(0.14f, 0.09f, 0.34f), Triple(0.31f, 0.07f, 0.42f), Triple(0.55f, 0.10f, 0.38f),
        ).forEach { (x, width, height) ->
            drawRect(TowerFar, Offset(w * x, h * (0.8f - height)), Size(w * width, h * height))
        }
        listOf(
            Triple(0.22f, 0.08f, 0.33f), Triple(0.42f, 0.11f, 0.44f),
            Triple(0.68f, 0.09f, 0.50f), Triple(0.79f, 0.10f, 0.58f),
        ).forEach { (x, width, height) ->
            drawRect(TowerNear, Offset(w * x, h * (0.8f - height)), Size(w * width, h * height))
        }
        for (i in 0..11) {
            val colour = if (i % 2 == 0) LeafDark else LeafLight
            drawCircle(colour, radius = w * (0.07f + 0.02f * (i % 3)), center = Offset(w * i / 11f, h * 0.8f))
        }
        drawRect(LeafLight, Offset(0f, h * 0.8f), Size(w, h * 0.2f))
    }
}
