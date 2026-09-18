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
| Routing | `go_router` | Declarative, deep-link capable; the route table is `lib/router/` (`AppRoutes` + `AppRouterProvider`), composition root beside `service_locator.dart` |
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
`router/` and `bootstrap.dart` only — `tool/check_architecture.dart` enforces it as the
`translate-here` rule. A `Failure` carries a key or a developer-facing string, never a translated
sentence; the bloc maps it to a getter name and the page resolves it. A shared widget under
`core/common/` takes its display strings as constructor parameters and reads nothing itself.

**Adding a string.** Add the key and its `@key` description to `app_sr.arb` — `required-resource-attributes`
means a template key without a description fails generation — then add the translation to `app_en.arb`
and run `flutter pub get`.

**A key missing from `app_en.arb` renders in Serbian.** `gen-l10n` fills it from the template and only
warns; `required-resource-attributes` guards the template alone. `untranslated-messages-file` writes that
warning to `lib/l10n/untranslated_messages.txt` — gitignored, and `{}` while the catalogues match.

---

## Agent tooling

The `dart-flutter` plugin (`flutter/agent-plugins`) is installed: an MCP server and ~23 skills.

**The toolchain goes through `dart-mcp-server`, never the shell.** `analyze_files`, `dart_format`,
`dart_fix`, `pub`, `run_tests`, `launch_app` / `list_devices`, `hot_reload` / `hot_restart`,
`get_runtime_errors`, `get_widget_tree`. `AGENTS.md` → Commands carries the mapping;
a pre-tool-use hook, `prefer-dart-mcp.sh`, blocks the shell equivalents, with a
`# mcp-unavailable` escape hatch.

**Skills, triaged.** Check this table on every task — both when you intend to use a skill and when you think none applies.

| Skill | Local standing |
| --- | --- |
| `dart-add-unit-test`, `flutter-add-widget-test`, `flutter-add-integration-test` | **Apply only when the user has asked for tests.** `test/` mirrors `lib/` one for one. |
| `dart-run-static-analysis` | **Applied**, driven through `analyze_files` / `dart_fix` rather than the shell commands it names. `analysis_options.yaml` carries its three strict type modes and its generated-file `exclude:` (R25, R27) — the exclude list is kept identical to `_isGenerated` in `tool/check_architecture.dart`. |
| `dart-fix-runtime-errors`, `flutter-fix-layout-issues` | **Apply** as written — both are MCP-driven already. |
| `dart-collect-coverage`, `dart-resolve-package-conflicts` | **Apply.** `custom_lint` and `freezed` cannot coexist here (`pubspec.yaml`). |
| `flutter-build-responsive-layout` | **Applied to the foundation, and applies to every feature.** `AppBreakpoints` in `core/config/theme/app_spacing.dart` is the token; the shared views constrain to `readableContentWidth` (R28). Layout decisions come from the constraints a widget is given — never from the platform, the device class or the orientation. |
| `flutter-add-widget-preview` | **Applied.** `lib/core/common/previews.dart` previews the shared kit in both brightnesses against the real `AppTheme` (R29); `flutter widget-preview start` runs it. A feature's own previews go beside its widgets. The skill's example is stale on one point: `PreviewBuilder` exposes `build()`, not `toPreview()`. |
| `dart-write-documentation` | **Apply.** `comment_references: true` makes an unresolvable `[identifier]` in a doc comment an analyzer finding (R26). |
| `dart-use-pattern-matching` | **Apply.** The exhaustive `switch` over `Ok` / `Err` is the house idiom. |
| `dart-generate-test-mocks` | **Apply only after a decision.** It brings `mockito` + `build_runner`; the architecture guide assumes hand-written fakes against the abstract data source. Pick one and record it here before the first test. |
| `flutter-setup-localization` | **Governs**, with the two departures recorded above. |
| `flutter-setup-declarative-routing` | **Reference only.** `go_router` is already configured in `lib/router/`; use the skill for mechanics, never to restructure what exists. Its second workflow, platform deep linking, is **deferred** — it needs a domain and a release fingerprint (O6, blocked on O4). |
| `flutter-implement-json-serialization` | **Adapted.** Serialisation is `fromMap` / `toMap` against Firestore, lives in `data/models/`, and the entity never carries it. Take the mechanics, not the placement. |
| `flutter-use-http-package` | **Adapted.** `http` is reached only behind an interface in `core/infrastructure/`, never from a bloc, page or use case. |
| `flutter-apply-architecture-best-practices` | **Overruled.** Flutter's UI/Logic/Data layering with MVVM view models is a different decomposition end to end; `clean-architecture-structure.md` wins. |
| `dart-use-primary-constructors` | **Not adopted.** The codebase declares constructors first and `final` fields after, consistently. Do not mix syntaxes mid-project. |
| `dart-migrate-to-checks-package` | **Deferred.** No test suite to migrate; revisit if one is written against `package:matcher`. |
| `dart-build-cli-app`, `dart-setup-ffi-assets`, `dart-use-ffigen` | **Not applicable.** No native code; `tool/check_architecture.dart` is a zero-dependency script. |
