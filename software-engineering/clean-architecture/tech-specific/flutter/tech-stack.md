# Dart & Flutter project tech stack

Tech Stack & Guidelines

## Tech stack

| Axis | Choice | Purpose |
| --- | --- | --- |
| State management | `flutter_bloc` (BLoC + Cubit) | Explicit, replayable events/states; the most testable presentation layer, and the conventional partner to strict Clean Architecture in Flutter |
| Widget-local state | `flutter_hooks` | Ephemeral widget state — controllers, tickers, listeners — without a `StatefulWidget`. Never a substitute for a BLoC: anything a use case feeds stays in the BLoC |
| Dependency injection | `get_it` | Service locator kept at the composition root only; registration is hand-written, one module per feature |
| Folder topology | **Feature-first** | Each feature is self-contained and deletable in one `rm -rf` |
| Error propagation | Sealed `Result<T>` | Compiler-enforced failure handling, zero dependencies, idiomatic modern Dart |
| Value equality | `equatable` | Entities and value objects extend `Equatable` and list their fields in `props`. The only pub package `domain/` may import |
| Backend | Firebase (Firestore + Auth) | Confined entirely behind data sources |
| Networking | `http` + `connectivity_plus` | Firebase covers the app's own data; plain HTTP is for the few third-party endpoints. Both sit behind an interface in `core/infrastructure/` |
| Routing | `go_router` | Declarative, deep-link capable; routes live in `core/config/router/` |
| Localization | Flutter's own `gen-l10n` — `flutter_localizations` + `intl`, configured by `l10n.yaml` | The official Flutter approach (the `flutter-setup-localization` skill), not a third-party package. ARB catalogues in `lib/l10n/`; `flutter gen-l10n` runs from `generate: true` and writes `AppLocalizations` beside them, committed. Serbian (`app_sr.arb`) is the template. `AppLocalizations.of(context).someKey` is read in `pages/` and `widgets/` only — a BLoC emits a key name, never a sentence. `flutter_localizations` covers Material/Cupertino's own strings; `intl` covers date and number formatting |
| Locale choice | `LocaleController` + `shared_preferences` | `gen-l10n` only reads the device locale, so first-launch Serbian, runtime switching and persistence are ours: a `ValueNotifier<Locale>` in `core/config/translations/`, reached through the `LocaleScope` inherited widget and awaited by `bootstrap.dart` before `runApp` |
| Code generation | `freezed` + `flutter_gen` via `build_runner` | Freezed writes the sealed BLoC event/state unions in `presentation/`; `flutter_gen` types the asset and font references. Never in `domain/` — entities get equality from `equatable` |

---

## Localization

Flutter's first-party generator governs, per the official `flutter-setup-localization` skill.
Where that skill and this project differ, the difference is written down here.

| | |
| --- | --- |
| Catalogues | `lib/l10n/app_sr.arb` (template) and `lib/l10n/app_en.arb` |
| Config | `l10n.yaml` at the repository root |
| Generated | `lib/l10n/app_localizations*.dart` — committed, never hand-edited |
| Regenerate | `flutter pub get` (or `flutter gen-l10n`) |

**Two deliberate departures from the skill's examples:**

1. **No `synthetic-package`.** The skill still shows `synthetic-package: true` and the
   `package:flutter_gen/gen_l10n/…` import. That mechanism was removed in Flutter 3.32; this project
   is on 3.41, so the generator writes real source into `arb-dir` and it is imported by path
   (`package:petco/l10n/app_localizations.dart`). Do not add the key back.
2. **Serbian is the template, and the template file is `app_sr.arb`, not `app_sr_Latn_RS.arb`.**
   `gen-l10n` requires a base-language catalogue as the fallback for any script or country variant,
   and only one Serbian variant ships — so the base file *is* that variant. The script code still
   matters at runtime: `supported_locales.dart` names `sr_Latn_RS` so `GlobalMaterialLocalizations`
   renders the framework's own strings in Latin rather than Cyrillic, which is why `MaterialApp`
   takes that list and not `AppLocalizations.supportedLocales`.

**Where a string may be resolved.** `AppLocalizations` is read in `pages/`, `widgets/`,
`core/config/router/` and `bootstrap.dart` only — `tool/check_architecture.dart` enforces it as the
`translate-here` rule. A `Failure` carries a key or a developer-facing string, never a translated
sentence; the bloc maps it to a getter name and the page resolves it. A shared widget under
`core/common/` takes its display strings as constructor parameters and reads nothing itself.

**Adding a string.** Add the key and its `@key` description to `app_sr.arb` — `required-resource-attributes`
means a template key without a description fails generation — then add the translation to `app_en.arb`
and run `flutter pub get`.

