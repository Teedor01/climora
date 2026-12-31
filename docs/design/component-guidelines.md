# Component guidelines

All components are in `ui/components/`. See [design-system.md](design-system.md) for tokens.

| Component | Use it for | States |
|---|---|---|
| `ClimoraPrimaryButton` | The main action. Aim for one per screen | Normal, pressed and focused (Material), disabled, loading |
| `ClimoraSecondaryButton` | Alternative actions | Same as primary |
| `ClimoraTextField` | Single-line input | Empty, focused, filled, disabled, error, supporting text |
| `ClimoraPasswordField` | Passwords | Text field states, plus hidden and shown |
| `ClimoraCard` | Grouping related content | Static |
| `WeatherInfoCard` | Current conditions for one place | Fresh, stale, expired; with or without status |
| `StatusBadge` | A short status | Success, warning, elevated, error, info |
| `LoadingPanel` | A region that is loading | With or without message |
| `EmptyPanel` | No data yet | With or without action |
| `ErrorPanel` | A failure the user can retry | Normal, retrying; with or without title |
| `SectionHeader` | Title of a section | With or without action |
| `ScreenColumn` | Screen frame and title | Scrolls |

## Examples

```kotlin
ClimoraPrimaryButton(text = label, onClick = onSubmit, loading = submitting)

ClimoraTextField(
    value = email,
    onValueChange = onEmailChange,
    label = emailLabel,
    errorMessage = emailError, // null when valid
)

WeatherInfoCard(
    location = place,
    temperature = temperature,
    condition = condition,
    updatedText = updated,
    freshness = Freshness.of(fetchedAt, now),
    status = status, // null when there is no assessment
)

ErrorPanel(message = message, onRetry = onRetry, retrying = retrying)
```

## Rules

- Never say or imply conditions are safe when data is missing or expired. `WeatherInfoCard` hides the status when data is expired; pass `status = null` when there is no assessment.
- Format temperatures, times and units before passing them in.
- Error messages say what happened and what to do.
- A loading button ignores taps. Keep its label.

## Demonstration

Open `android/app/src/debug/java/com/climora/app/ui/catalog/ComponentCatalog.kt` in Android Studio and select **Split** or **Design**. It has light and dark previews of buttons, inputs, cards, states, typography and colours. Use **Interactive mode** on the inputs preview to see focus and password visibility. It is in the debug source set, so it is not in staging or release builds and has no navigation route.
