package com.climora.app.ui.components

/** The screen states listed in the application architecture. */
sealed interface UiState<out T> {
    data object Loading : UiState<Nothing>
    data class Content<T>(val data: T) : UiState<T>
    data object Empty : UiState<Nothing>
    data object Error : UiState<Nothing>
    data class Stale<T>(val data: T) : UiState<T>
    data class Expired<T>(val data: T) : UiState<T>

    /** [cached] is null when there is nothing to show offline. */
    data class Offline<T>(val cached: T?) : UiState<T>
}
