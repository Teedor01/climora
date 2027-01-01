package com.climora.app.ui.auth

import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.error
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.climora.app.R
import com.climora.app.domain.Field
import com.climora.app.domain.FieldProblem
import com.climora.app.domain.RegistrationInput
import com.climora.app.ui.components.ClimoraPrimaryButton
import com.climora.app.ui.onboarding.StatusBarIcons
import com.climora.app.ui.onboarding.entrance
import com.climora.app.ui.theme.DeepTeal

@Composable
fun RegisterScreen(
    state: RegisterState,
    onEdit: (Field, (RegistrationInput) -> RegistrationInput) -> Unit,
    onSubmit: () -> Unit,
    onLogin: () -> Unit,
) {
    val focus = LocalFocusManager.current
    val input = state.input
    val submit = { focus.clearFocus(); onSubmit() }
    // Leaving mid-request would cancel the call after the server may have created the account.
    BackHandler(enabled = state.submitting) {}
    StatusBarIcons(dark = false)

    Column(
        Modifier.fillMaxSize().background(DeepTeal).statusBarsPadding().imePadding(),
    ) {
        Image(
            painterResource(R.drawable.climora_symbol),
            contentDescription = null,
            modifier = Modifier.padding(start = 20.dp, top = 4.dp, bottom = 12.dp).size(32.dp),
        )
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.surface, RoundedCornerShape(topStart = 24.dp, topEnd = 24.dp))
                .verticalScroll(rememberScrollState())
                .navigationBarsPadding()
                .padding(horizontal = 24.dp, vertical = 24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Column(
                Modifier.widthIn(max = 420.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Image(
                    painterResource(R.drawable.climora_symbol),
                    contentDescription = stringResource(R.string.app_name),
                    modifier = Modifier.size(80.dp).entrance(),
                )
                Spacer(Modifier.height(4.dp))
                Text(
                    stringResource(R.string.register_title),
                    style = MaterialTheme.typography.headlineMedium,
                    color = MaterialTheme.colorScheme.onSurface,
                    modifier = Modifier.entrance(70),
                )
                Text(
                    stringResource(R.string.register_subtitle),
                    style = MaterialTheme.typography.bodyLarge,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.entrance(130),
                )
                Spacer(Modifier.height(4.dp))

                RegisterField(
                    value = input.name,
                    onChange = { v -> onEdit(Field.NAME) { it.copy(name = v) } },
                    label = R.string.register_name, icon = R.drawable.ic_person,
                    error = state.errorFor(Field.NAME), enabled = !state.submitting,
                    delay = 180, tag = "field_name",
                    keyboard = KeyboardOptions(capitalization = KeyboardCapitalization.Words, imeAction = ImeAction.Next),
                )
                RegisterField(
                    value = input.email,
                    onChange = { v -> onEdit(Field.EMAIL) { it.copy(email = v) } },
                    label = R.string.register_email, icon = R.drawable.ic_mail,
                    error = state.errorFor(Field.EMAIL), enabled = !state.submitting,
                    delay = 230, tag = "field_email",
                    keyboard = KeyboardOptions(keyboardType = KeyboardType.Email, imeAction = ImeAction.Next, autoCorrectEnabled = false),
                )
                RegisterField(
                    value = input.password,
                    onChange = { v -> onEdit(Field.PASSWORD) { it.copy(password = v) } },
                    label = R.string.register_password, icon = R.drawable.ic_lock,
                    error = state.errorFor(Field.PASSWORD), enabled = !state.submitting,
                    delay = 280, tag = "field_password", secret = true,
                    keyboard = KeyboardOptions(keyboardType = KeyboardType.Password, imeAction = ImeAction.Next, autoCorrectEnabled = false),
                )
                RegisterField(
                    value = input.confirmation,
                    onChange = { v -> onEdit(Field.CONFIRMATION) { it.copy(confirmation = v) } },
                    label = R.string.register_confirm, icon = R.drawable.ic_lock,
                    error = state.errorFor(Field.CONFIRMATION), enabled = !state.submitting,
                    delay = 330, tag = "field_confirm", secret = true,
                    keyboard = KeyboardOptions(keyboardType = KeyboardType.Password, imeAction = ImeAction.Done, autoCorrectEnabled = false),
                    onDone = submit,
                )

                Column(Modifier.fillMaxWidth().entrance(370)) {
                    Row(
                        Modifier.fillMaxWidth().testTag("privacy").toggleable(
                            value = input.acceptedPrivacy,
                            enabled = !state.submitting,
                            role = Role.Checkbox,
                        ) { v -> onEdit(Field.PRIVACY) { it.copy(acceptedPrivacy = v) } }
                            .padding(vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        Checkbox(checked = input.acceptedPrivacy, onCheckedChange = null)
                        Text(
                            stringResource(R.string.register_privacy),
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurface,
                        )
                    }
                    ErrorText(state.errorFor(Field.PRIVACY))
                }

                ErrorText(state.formError?.let { stringResource(it.message()) })

                ClimoraPrimaryButton(
                    text = stringResource(R.string.register_submit),
                    onClick = submit,
                    loading = state.submitting,
                    modifier = Modifier.fillMaxWidth().testTag("register_submit").entrance(400),
                )
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.entrance(440),
                ) {
                    Text(
                        stringResource(R.string.register_have_account),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurface,
                    )
                    TextButton(onClick = onLogin, enabled = !state.submitting) {
                        Text(stringResource(R.string.register_login))
                    }
                }
            }
        }
    }
}

@Composable
private fun RegisterField(
    value: String,
    onChange: (String) -> Unit,
    label: Int,
    icon: Int,
    error: String?,
    enabled: Boolean,
    delay: Int,
    tag: String,
    keyboard: KeyboardOptions,
    secret: Boolean = false,
    onDone: (() -> Unit)? = null,
) {
    // Not saved, so a password is hidden again after the screen is recreated.
    var visible by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxWidth().entrance(delay)) {
        OutlinedTextField(
            value = value,
            onValueChange = onChange,
            modifier = Modifier.fillMaxWidth().testTag(tag)
                .semantics { if (error != null) error(error) },
            enabled = enabled,
            singleLine = true,
            isError = error != null,
            placeholder = { Text(stringResource(label)) },
            leadingIcon = { Icon(painterResource(icon), contentDescription = null) },
            trailingIcon = if (!secret) null else {
                {
                    IconButton(onClick = { visible = !visible }, modifier = Modifier.testTag("${tag}_toggle")) {
                        Icon(
                            painterResource(if (visible) R.drawable.ic_visibility_off else R.drawable.ic_visibility),
                            contentDescription = stringResource(
                                if (visible) R.string.password_hide else R.string.password_show,
                            ),
                        )
                    }
                }
            },
            visualTransformation =
                if (secret && !visible) PasswordVisualTransformation() else VisualTransformation.None,
            keyboardOptions = keyboard,
            keyboardActions = KeyboardActions(onDone = onDone?.let { action -> { action() } }),
            shape = RoundedCornerShape(14.dp),
        )
        ErrorText(error)
    }
}

/** Expands into place so the content below slides instead of jumping. */
@Composable
private fun ErrorText(message: String?) {
    var last by remember { mutableStateOf("") }
    if (message != null) last = message
    AnimatedVisibility(
        visible = message != null,
        enter = expandVertically() + fadeIn(),
        exit = shrinkVertically() + fadeOut(),
    ) {
        Text(
            last,
            color = MaterialTheme.colorScheme.error,
            style = MaterialTheme.typography.bodySmall,
            textAlign = TextAlign.Start,
            modifier = Modifier.fillMaxWidth().padding(start = 12.dp, top = 4.dp)
                .semantics { liveRegion = LiveRegionMode.Polite },
        )
    }
}

@Composable
private fun RegisterState.errorFor(field: Field): String? {
    serverErrors[field]?.let { return it }
    val problem = problems[field] ?: return null
    return stringResource(
        when {
            field == Field.PRIVACY -> R.string.error_privacy
            problem == FieldProblem.REQUIRED -> R.string.error_required
            problem == FieldProblem.TOO_LONG -> R.string.error_too_long
            problem == FieldProblem.INVALID_EMAIL -> R.string.error_email
            problem == FieldProblem.TOO_SHORT -> R.string.error_password_short
            else -> R.string.error_mismatch
        },
    )
}

private fun FormError.message() = when (this) {
    FormError.OFFLINE -> R.string.error_offline
    FormError.TOO_MANY -> R.string.error_too_many
    FormError.UPDATE_REQUIRED -> R.string.error_update
    FormError.NOT_SAVED -> R.string.error_not_saved
    FormError.SERVER -> R.string.error_server
}
