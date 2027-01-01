package com.climora.app.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

// The platform font: no font files to ship, and full support for system font scaling.
private fun style(size: Int, lineHeight: Int, weight: FontWeight, tracking: Double) = TextStyle(
    fontFamily = FontFamily.Default,
    fontWeight = weight,
    fontSize = size.sp,
    lineHeight = lineHeight.sp,
    letterSpacing = tracking.sp,
)

internal val ClimoraTypography = Typography(
    displayLarge = style(40, 48, FontWeight.Bold, -0.5),
    displayMedium = style(34, 42, FontWeight.Bold, -0.25),
    displaySmall = style(30, 38, FontWeight.Bold, 0.0),
    headlineLarge = style(28, 36, FontWeight.Bold, 0.0),
    headlineMedium = style(24, 32, FontWeight.Bold, 0.0),
    headlineSmall = style(22, 28, FontWeight.SemiBold, 0.0),
    titleLarge = style(20, 28, FontWeight.SemiBold, 0.0),
    titleMedium = style(16, 24, FontWeight.SemiBold, 0.15),
    titleSmall = style(14, 20, FontWeight.SemiBold, 0.1),
    bodyLarge = style(16, 24, FontWeight.Normal, 0.25),
    bodyMedium = style(14, 20, FontWeight.Normal, 0.25),
    bodySmall = style(12, 16, FontWeight.Normal, 0.4),
    labelLarge = style(14, 20, FontWeight.SemiBold, 0.1),
    labelMedium = style(12, 16, FontWeight.Medium, 0.5),
    labelSmall = style(11, 16, FontWeight.Medium, 0.5),
)
