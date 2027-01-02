package com.climora.app

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipeLeft
import androidx.compose.ui.test.swipeRight
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.climora.app.ui.auth.RegisterScreen
import com.climora.app.ui.auth.RegisterState
import com.climora.app.ui.onboarding.WelcomeScreen
import com.climora.app.ui.theme.ClimoraTheme
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class RegisterScreenTest {
    @get:Rule
    val compose = createComposeRule()

    @Test
    fun getStartedCallsBack() {
        var started by mutableStateOf(false)
        compose.setContent { ClimoraTheme { WelcomeScreen(onGetStarted = { started = true }) } }
        compose.onNodeWithText("Back").assertDoesNotExist()
        compose.onNodeWithText("Next").performClick()
        compose.onNodeWithText("Next").performClick()
        compose.onNodeWithText("Get Started").performClick()
        compose.runOnIdle { assertTrue(started) }
    }

    @Test
    fun swipeAndBackKeepTheIndicatorInStep() {
        compose.setContent { ClimoraTheme { WelcomeScreen(onGetStarted = {}) } }
        compose.onNodeWithTag("welcome_pager").performTouchInput { swipeLeft() }
        compose.onNodeWithContentDescription("Slide 2 of 3").assertIsDisplayed()
        compose.onNodeWithText("Back").performClick()
        compose.onNodeWithContentDescription("Slide 1 of 3").assertIsDisplayed()
        compose.onNodeWithTag("welcome_pager").performTouchInput { swipeRight() }
        compose.onNodeWithContentDescription("Slide 1 of 3").assertIsDisplayed()
    }

    @Test
    fun passwordVisibilityToggles() {
        compose.setContent {
            ClimoraTheme { RegisterScreen(RegisterState(), { _, _ -> }, {}, {}) }
        }
        compose.onNodeWithTag("field_password_toggle", useUnmergedTree = true).performScrollTo().performClick()
        compose.onNodeWithContentDescription("Hide password").assertIsDisplayed()
    }
}
