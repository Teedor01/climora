package com.climora.app.ui.settings

import com.climora.app.data.repository.SessionRepository
import com.climora.app.data.security.TokenStore
import com.climora.app.ui.components.UiState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class SettingsViewModelTest {
    private val dispatcher = UnconfinedTestDispatcher()

    @Before
    fun setUp() = Dispatchers.setMain(dispatcher)

    @After
    fun tearDown() = Dispatchers.resetMain()

    private fun viewModel(read: () -> String?): SettingsViewModel {
        val store = object : TokenStore {
            override fun read() = read()
            override fun write(token: String) = Unit
            override fun clear() = Unit
        }
        return SettingsViewModel(SessionRepository(store, dispatcher))
    }

    @Test
    fun `reports a signed out session`() {
        assertEquals(UiState.Content(false), viewModel { null }.signedIn.value)
    }

    @Test
    fun `reports an error when the token cannot be read`() {
        assertEquals(UiState.Error, viewModel { error("unreadable") }.signedIn.value)
    }
}
