package com.climora.app.ui.settings

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.climora.app.data.repository.SessionRepository
import com.climora.app.ui.components.UiState
import kotlin.coroutines.cancellation.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class SettingsViewModel(private val sessionRepository: SessionRepository) : ViewModel() {
    private val _signedIn = MutableStateFlow<UiState<Boolean>>(UiState.Loading)
    val signedIn: StateFlow<UiState<Boolean>> = _signedIn.asStateFlow()

    init {
        refresh()
    }

    fun refresh() {
        _signedIn.value = UiState.Loading
        viewModelScope.launch {
            _signedIn.value = try {
                UiState.Content(sessionRepository.isSignedIn())
            } catch (e: CancellationException) {
                throw e
            } catch (_: Exception) {
                UiState.Error
            }
        }
    }
}
