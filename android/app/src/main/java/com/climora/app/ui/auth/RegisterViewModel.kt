package com.climora.app.ui.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.climora.app.data.repository.AuthRepository
import com.climora.app.data.repository.RegisterResult
import com.climora.app.domain.Field
import com.climora.app.domain.FieldProblem
import com.climora.app.domain.RegistrationInput
import com.climora.app.domain.RegistrationValidator
import com.climora.app.domain.Start
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

enum class FormError { OFFLINE, TOO_MANY, UPDATE_REQUIRED, NOT_SAVED, SERVER }

data class RegisterState(
    val input: RegistrationInput = RegistrationInput(),
    val problems: Map<Field, FieldProblem> = emptyMap(),
    val serverErrors: Map<Field, String> = emptyMap(),
    val formError: FormError? = null,
    val submitting: Boolean = false,
    val done: Start? = null,
)

/** Input stays in memory only, so passwords are never written to saved instance state. */
class RegisterViewModel(
    private val repository: AuthRepository,
    private val deviceName: String,
) : ViewModel() {
    private val _state = MutableStateFlow(RegisterState())
    val state = _state.asStateFlow()

    fun edit(field: Field, change: (RegistrationInput) -> RegistrationInput) {
        if (_state.value.submitting) return
        _state.update {
            it.copy(
                input = change(it.input),
                problems = it.problems - field,
                serverErrors = it.serverErrors - field,
                formError = null,
            )
        }
    }

    fun submit() {
        val current = _state.value
        if (current.submitting || current.done != null) return
        val problems = RegistrationValidator.validate(current.input)
        if (problems.isNotEmpty()) {
            _state.update { it.copy(problems = problems, serverErrors = emptyMap()) }
            return
        }
        // Set before launching, so a second tap cannot start a second request.
        _state.update {
            it.copy(submitting = true, problems = emptyMap(), serverErrors = emptyMap(), formError = null)
        }
        viewModelScope.launch {
            val result = repository.register(current.input, deviceName)
            _state.update {
                val idle = it.copy(submitting = false)
                when (result) {
                    is RegisterResult.Success ->
                        idle.copy(input = RegistrationInput(), done = result.start)
                    is RegisterResult.Invalid -> idle.copy(serverErrors = result.errors)
                    RegisterResult.Offline -> idle.copy(formError = FormError.OFFLINE)
                    RegisterResult.TooManyAttempts -> idle.copy(formError = FormError.TOO_MANY)
                    RegisterResult.UpdateRequired -> idle.copy(formError = FormError.UPDATE_REQUIRED)
                    RegisterResult.NotSaved -> idle.copy(formError = FormError.NOT_SAVED)
                    RegisterResult.ServerProblem -> idle.copy(formError = FormError.SERVER)
                }
            }
        }
    }
}
