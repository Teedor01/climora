package com.climora.app

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.junit4.v2.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.test.platform.app.InstrumentationRegistry
import com.climora.app.data.security.KeystoreTokenStore
import org.junit.rules.ExternalResource
import org.junit.rules.RuleChain
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.climora.app.ui.navigation.TopLevelDestination
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class NavigationTest {
    val compose = createAndroidComposeRule<MainActivity>()

    // The app now opens on onboarding unless a session exists, so seed one before launch.
    private val session = object : ExternalResource() {
        private fun store() = KeystoreTokenStore(InstrumentationRegistry.getInstrumentation().targetContext)
        override fun before() = store().write("instrumentation-token")
        override fun after() = store().clear()
    }

    @get:Rule
    val rules: RuleChain = RuleChain.outerRule(session).around(compose)

    @Before
    fun waitForHome() {
        compose.waitUntil(5_000) {
            compose.onAllNodesWithTag("nav_home").fetchSemanticsNodes().isNotEmpty()
        }
    }

    private fun string(id: Int) = compose.activity.getString(id)

    @Test
    fun launchesOnHome() {
        compose.onNodeWithText(string(R.string.home_description)).assertIsDisplayed()
    }

    @Test
    fun everyTopLevelDestinationOpens() {
        val expected = mapOf(
            TopLevelDestination.BRIEFING to R.string.briefing_title,
            TopLevelDestination.ALERTS to R.string.alerts_title,
            TopLevelDestination.ENVIRONMENT to R.string.environment_title,
            TopLevelDestination.SETTINGS to R.string.settings_open_auth,
            TopLevelDestination.HOME to R.string.home_description,
        )
        expected.forEach { (destination, visibleText) ->
            compose.onNodeWithTag("nav_${destination.route}").performClick().assertIsSelected()
            compose.onNodeWithText(string(visibleText)).assertIsDisplayed()
        }
    }

    @Test
    fun signInOpensFromSettingsAndReturns() {
        compose.onNodeWithTag("nav_settings").performClick()
        compose.onNodeWithText(string(R.string.settings_open_auth)).performClick()
        compose.onNodeWithText(string(R.string.auth_not_available)).assertIsDisplayed()

        compose.onNodeWithText(string(R.string.action_back)).performClick()
        compose.onNodeWithText(string(R.string.settings_open_auth)).assertIsDisplayed()
    }
}
