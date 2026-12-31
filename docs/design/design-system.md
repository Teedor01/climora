# Climora design system (Android)

Palette 3: Deep Teal. This describes the code in `android/app/src/main/java/com/climora/app/ui/`. If the two differ, fix one of them in the same change. Reference image: [`climora-ui-design.png`](climora-ui-design.png). Component rules: [`component-guidelines.md`](component-guidelines.md).

## Colour

Brand anchors from the reference image:

| Name | HEX | Use |
|---|---|---|
| Deep teal | `#123B40` | Light theme primary |
| White | `#FFFFFF` | Light surface, text on deep teal |
| Aqua (`ClimoraAccent`) | `#42D6D0` | Secondary button outline; dark theme primary |
| Amber | `#F1B24A` | Dark theme tertiary |

All other values are derived from these for the implementation. The reference image does not specify them, so the designer should confirm them.

Aqua (1.79:1) and amber (1.87:1) fail text contrast on white. **Never use them for text or meaningful icons on a light surface.**

Read colours with `MaterialTheme.colorScheme`. The theme follows the system light or dark setting. The architecture lists dark mode as PROPOSED; it is implemented because the app already supported it and the reference shows it.

| Role | Use | Light | Dark |
|---|---|---|---|
| `primary` | Brand: main buttons, focus, links | `#123B40` | `#42D6D0` |
| `onPrimary` | Material 3 role | `#FFFFFF` | `#06282B` |
| `primaryContainer` | Material 3 role | `#CDF3F1` | `#1C545B` |
| `onPrimaryContainer` | Material 3 role | `#08292D` | `#CDF3F1` |
| `inversePrimary` | Material 3 role | `#42D6D0` | `#123B40` |
| `secondary` | Secondary emphasis, empty state icon | `#0E6B6F` | `#9ADBD8` |
| `onSecondary` | Material 3 role | `#FFFFFF` | `#06282B` |
| `secondaryContainer` | Material 3 role | `#D9EEEF` | `#1F4A50` |
| `onSecondaryContainer` | Material 3 role | `#08292D` | `#CDF3F1` |
| `tertiary` | Warm accent (amber) | `#835500` | `#F1B24A` |
| `onTertiary` | Material 3 role | `#FFFFFF` | `#2B1B00` |
| `tertiaryContainer` | Material 3 role | `#FFE3B5` | `#5C3F00` |
| `onTertiaryContainer` | Material 3 role | `#2B1B00` | `#FFE3B5` |
| `background` | Screen background | `#F3FAFA` | `#071C1F` |
| `onBackground` | Material 3 role | `#0F2A2E` | `#E8F4F4` |
| `surface` | Cards and sheets | `#FFFFFF` | `#0B2529` |
| `onSurface` | Body text | `#0F2A2E` | `#E8F4F4` |
| `surfaceVariant` | Material 3 role | `#E3F0F1` | `#17383D` |
| `onSurfaceVariant` | Supporting text and captions | `#435C63` | `#ADC9CC` |
| `surfaceTint` | Material 3 role | `#123B40` | `#42D6D0` |
| `inverseSurface` | Material 3 role | `#123B40` | `#E8F4F4` |
| `inverseOnSurface` | Material 3 role | `#FFFFFF` | `#123B40` |
| `error` | Errors | `#B3261E` | `#FFB4AB` |
| `onError` | Material 3 role | `#FFFFFF` | `#410002` |
| `errorContainer` | Material 3 role | `#FFDAD6` | `#7A1712` |
| `onErrorContainer` | Material 3 role | `#410002` | `#FFDAD6` |
| `outline` | Input borders | `#5F8288` | `#6F969B` |
| `outlineVariant` | Card borders and dividers | `#CFE2E3` | `#23484D` |
| `scrim` | Material 3 role | `#000000` | `#000000` |
| `surfaceBright` | Material 3 role | `#FFFFFF` | `#1D474D` |
| `surfaceDim` | Material 3 role | `#D5E6E7` | `#071C1F` |
| `surfaceContainerLowest` | Material 3 role | `#FFFFFF` | `#051619` |
| `surfaceContainerLow` | Material 3 role | `#F8FCFC` | `#0E2A2E` |
| `surfaceContainer` | Material 3 role | `#EDF6F6` | `#103034` |
| `surfaceContainerHigh` | Material 3 role | `#E7F2F3` | `#123B40` |
| `surfaceContainerHighest` | Material 3 role | `#E3F0F1` | `#18444A` |

### Status colours

Read with `MaterialTheme.statusColors`. Each tone is `accent / container / onContainer`.

| Tone | Light | Dark |
|---|---|---|
| `success` | `#17703A` / `#DCF5E3` / `#0B3D1C` | `#6FD992` / `#12462A` / `#C9F2D6` |
| `warning` | `#7A5600` / `#FFF1C2` / `#3D2B00` | `#F4C95D` / `#4A3800` / `#FFEBB0` |
| `elevated` | `#9A4600` / `#FFE2C7` / `#4A2000` | `#FFAE6B` / `#5C2E0A` / `#FFDCC2` |
| `error` | `#B3261E` / `#FFDAD6` / `#410002` | `#FFB4AB` / `#7A1712` / `#FFDAD6` |
| `info` | `#0A607F` / `#D3EEF8` / `#06344A` | `#7FD0F0` / `#0D4258` / `#CDEEFB` |

The reference levels map as: Safe or Normal = `success`, Caution = `warning`, Elevated or High Risk = `elevated`, Severe = `error`. `info` is for neutral notices. Show a status with an icon and words, never colour alone.

### Contrast

`ColorContrastTest` requires 4.5:1 for text pairs and 3:1 for input borders in both themes. It does not cover every possible combination, disabled controls, or decorative borders.

## Typography

Platform font, sizes in `sp` so they follow the system font size.

| Style | Use | Size/line (sp) | Weight | Letter spacing (sp) |
|---|---|---|---|---|
| `displayLarge` | Display | 40/48 | Bold | -0.5 |
| `displayMedium` | Temperature reading | 34/42 | Bold | -0.25 |
| `displaySmall` | Display | 30/38 | Bold | 0.0 |
| `headlineLarge` | Headline | 28/36 | Bold | 0.0 |
| `headlineMedium` | Screen title | 24/32 | Bold | 0.0 |
| `headlineSmall` | Headline | 22/28 | SemiBold | 0.0 |
| `titleLarge` | Section heading | 20/28 | SemiBold | 0.0 |
| `titleMedium` | Card title | 16/24 | SemiBold | 0.15 |
| `titleSmall` | Small title | 14/20 | SemiBold | 0.1 |
| `bodyLarge` | Main body | 16/24 | Normal | 0.25 |
| `bodyMedium` | Secondary body | 14/20 | Normal | 0.25 |
| `bodySmall` | Caption, supporting text | 12/16 | Normal | 0.4 |
| `labelLarge` | Button text | 14/20 | SemiBold | 0.1 |
| `labelMedium` | Label | 12/16 | Medium | 0.5 |
| `labelSmall` | Small label | 11/16 | Medium | 0.5 |

## Spacing and layout

`ClimoraSpacing`, on a 4 dp grid: `xxs` 4, `xs` 8, `sm` 12, `md` 16, `lg` 24, `xl` 32, `xxl` 48.

| Convention | Token | Value |
|---|---|---|
| Screen padding | `screenPadding` | 24 dp |
| Between sections | `sectionSpacing` | 24 dp |
| Between components | `componentSpacing` | 16 dp |
| Inside cards | `cardPadding` | 16 dp |

## Sizes (`ClimoraSizes`)

| Token | Value |
|---|---|
| `minTouchTarget` | 48 dp |
| `buttonMinHeight` | 52 dp |
| `fieldMinHeight` | 56 dp |
| `iconSmall` / `iconMedium` / `iconLarge` | 16 / 24 / 48 dp |
| `spinnerSmall` / `spinnerLarge` | 20 / 48 dp |
| `border` / `spinnerStroke` | 1 / 2 dp |
| `contentMaxWidth` | 600 dp |

Heights are minimums, so large fonts can grow them.

## Corner radius

| `MaterialTheme.shapes` | Radius | Use |
|---|---|---|
| `extraSmall` | 4 dp | Material defaults |
| `small` | 8 dp | Text fields, badges |
| `medium` | 12 dp | Cards |
| `large` / `extraLarge` | 16 / 24 dp | Large surfaces, dialogs |
| Pill (`CircleShape`) | Full | Buttons |

## Responsive layout

`ScreenColumn` scrolls, centres its content and limits it to 600 dp. There are no separate tablet or landscape layouts.

## Keeping it consistent

- No `Color(...)` outside `ui/theme`, and no literal `dp` or `sp` in screens or components. Add a token if one is missing.
- Use the Climora component when one exists. Extend it rather than copying it.
- Components take state and callbacks. They do not call view models or repositories.
- Put user-facing text in `strings.xml`.
- Check new UI in light, dark and at 200% font size.
