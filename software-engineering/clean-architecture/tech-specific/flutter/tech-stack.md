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
| Localization | `easy_localization` (+ `flutter_localizations`, `intl`) | JSON catalogues under `assets/translations/`; typed keys generated into `core/config/translations/locale_keys.g.dart`. Runtime switching via `context.setLocale`, persisted by `saveLocale`. `flutter_localizations` covers Material/Cupertino's own strings; `intl` covers date and number formatting. `.tr()` is called in `pages/` and `widgets/` only — a BLoC emits a key |
| Code generation | `freezed` + `flutter_gen` via `build_runner` | Freezed writes the sealed BLoC event/state unions in `presentation/`; `flutter_gen` types the asset and font references. Never in `domain/` — entities get equality from `equatable` |

---
