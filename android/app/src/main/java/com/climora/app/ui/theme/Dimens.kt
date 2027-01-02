package com.climora.app.ui.theme

import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Shapes
import androidx.compose.ui.unit.dp

/** Spacing scale on a 4 dp grid. */
object ClimoraSpacing {
    val xxs = 4.dp
    val xs = 8.dp
    val sm = 12.dp
    val md = 16.dp
    val lg = 24.dp
    val xl = 32.dp
    val xxl = 48.dp

    val screenPadding = lg
    val sectionSpacing = lg
    val componentSpacing = md
    val cardPadding = md
}

object ClimoraSizes {
    val minTouchTarget = 48.dp
    val buttonMinHeight = 52.dp
    val fieldMinHeight = 56.dp
    val iconSmall = 16.dp
    val iconMedium = 24.dp
    val iconLarge = 48.dp
    val spinnerSmall = 20.dp
    val spinnerLarge = 48.dp
    val border = 1.dp
    val spinnerStroke = 2.dp

    /** Content is centred and no wider than this on tablets and in landscape. */
    val contentMaxWidth = 600.dp
}

internal val ClimoraShapes = Shapes(
    extraSmall = RoundedCornerShape(4.dp),
    small = RoundedCornerShape(8.dp),
    medium = RoundedCornerShape(12.dp),
    large = RoundedCornerShape(16.dp),
    extraLarge = RoundedCornerShape(24.dp),
)
