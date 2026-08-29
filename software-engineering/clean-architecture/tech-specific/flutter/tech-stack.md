# Dart & Flutter project tech stack

Tech Stack & Guidelines

## Tech stack

| Axis | Choice | Purpose |
| --- | --- | --- |
| State management | `flutter_bloc` (BLoC + Cubit) | Explicit, replayable events/states; the most testable presentation layer, and the conventional partner to strict Clean Architecture in Flutter |
| Dependency injection | `get_it` | Service locator kept at the composition root only; registration is hand-written, one module per feature |
| Folder topology | **Feature-first** | Each feature is self-contained and deletable in one `rm -rf` |
| Error propagation | Sealed `Result<T>` | Compiler-enforced failure handling, zero dependencies, idiomatic modern Dart |
| Backend | Firebase (Firestore + Auth) | Confined entirely behind data sources |
| Networking | `http` + `connectivity_plus` | Firebase covers the app's own data; plain HTTP is for the few third-party endpoints. Both sit behind an interface in `core/infrastructure/` |
| Routing | `go_router` | Declarative, deep-link capable; routes live in `core/config/router/` |
| Code generation | `freezed` + `flutter_gen` via `build_runner` | Freezed writes the sealed BLoC event/state unions in `presentation/`; `flutter_gen` types the asset and font references. Never in `domain/` — entities write `==` by hand |

---

## Packages

None of these are installed yet. Add them to `pubspec.yaml` as the first feature is built.

```yaml
dependencies:
  bloc: ^9.0.0
  flutter_bloc: ^9.1.0
  equatable: ^2.0.5
  get_it: ^9.0.5
  go_router: ^17.0.0
  firebase_core: ^4.0.0
  cloud_firestore: ^6.0.0
  firebase_auth: ^6.0.0
  http: ^1.2.2
  connectivity_plus: ^7.0.0
  freezed_annotation: ^3.1.0

dev_dependencies:
  mocktail: ^1.0.3
  bloc_test: ^10.0.0
  build_runner: ^2.4.13
  freezed: ^3.2.0
  flutter_gen_runner: ^5.8.0
```

Resolve actual versions with `flutter pub add` rather than pasting these. `pubspec.lock` is
committed, so it — not the constraints above — is what pins a build; regenerate it with
`flutter pub get` and review the diff like any other change.

Generated files (`*.freezed.dart`, `*.g.dart`, `lib/config/flutter_gen/`) are committed too. Run
`dart run build_runner build --delete-conflicting-outputs` after touching an annotated class.

---

## Dependency injection

### The container

`core/config/injection_modules/service_locator.dart`:

```dart
import 'package:get_it/get_it.dart';

final serviceLocator = GetIt.instance;

Future<void> configureDependencies() async {
  registerCoreModule();
  registerAuthModule();
  registerOrdersModule();
}
```

Registration is hand-written — no codegen, and no DI annotations anywhere in the layers. Nothing
outside `injection_modules/` names get_it, so a use case, repository or data source is constructed by
hand in a test.

Third-party singletons (`FirebaseFirestore.instance`, `FirebaseAuth.instance`) are registered once in
the core module:

```dart
void registerCoreModule() {
  serviceLocator
    ..registerLazySingleton<FirebaseFirestore>(() => FirebaseFirestore.instance)
    ..registerLazySingleton<FirebaseAuth>(() => FirebaseAuth.instance);
}
```

One module per feature, each registering that feature's data sources, repository, use cases and
BLoCs — so deleting a feature means deleting its module and one line in `configureDependencies()`.

### Lifetimes

| Kind | Registration | Purpose |
| --- | --- | --- |
| Data sources | `registerLazySingleton<XDataSource>(() => XDataSourceImpl(...))` | Stateless, expensive to rebuild |
| Repositories | `registerLazySingleton<XRepository>(() => XRepositoryImpl(...))` | Single source of truth; must be shared |
| Use cases | `registerLazySingleton(() => XUseCase(serviceLocator()))` | Stateless |
| BLoCs | `registerFactory(() => XBloc(serviceLocator()))` | **Never a singleton.** Each page needs a fresh one; a shared BLoC leaks state between screens and blows up after `close()`. |

### The service-locator rule

**Only `presentation/bloc_container/` calls `serviceLocator<T>()`.** Every other class — page, widget, use case,
repository, data source — receives its dependencies through its constructor.

This is not a style preference. A class that reaches into `serviceLocator` internally cannot be unit-tested
without booting the whole container; a class with constructor dependencies is tested by passing it a
mock. Constructor injection is what makes the layering testable, and the container merely wires it up
once at the composition root.

---

## Firebase rules

Firebase is a detail. The domain must not be able to tell that we use it.

1. **`cloud_firestore` and `firebase_auth` may be imported only from `data/datasources/`.**
   Not from `data/repositories/`, not from `data/models/` — no, not even there — and obviously not
   from `domain/` or `presentation/`. The one exception is the composition root:
   `core/config/injection_modules/` names `FirebaseFirestore.instance` and `FirebaseAuth.instance`
   to register them, and injects them into the data sources.

   The DTO does need to build itself from a `DocumentSnapshot`, which would force a `cloud_firestore`
   import into `data/models/`. Avoid that: the data source unwraps the snapshot and passes
   `OrderModel.fromMap(doc.data()!, doc.id)` a plain `Map<String, dynamic>` plus the id. The model stays
   Firebase-free and its tests need no Firebase mocks.

2. **These types must never appear outside `data/datasources/`:** `DocumentSnapshot`,
   `QuerySnapshot`, `DocumentReference`, `CollectionReference`, `Timestamp`, `FieldValue`,
   `FirebaseException`, and `User` (the `firebase_auth` one — map it to the feature's own domain
   entity, which is a plain Dart class that happens to share the name).

3. **`Timestamp` → `DateTime` conversion happens in the data source**, before `fromMap` is called:
   the snapshot map is normalised so every `Timestamp` is already an ISO string or millis by the time
   the DTO sees it. `fromMap`/`toMap` therefore never name a Firebase type, and entities hold `DateTime`.

4. **Collection names are constants**, in `core/constants/firestore_collections.dart`. No string
   literal `'orders'` scattered through data sources — and no import of `core/constants/` from
   `data/` either: the injection module reads the constant and passes it to the data source as a
   constructor argument.

5. **"Firebase already gives me objects — why map twice?"** Because `OrderModel` is shaped by whatever
   the Firestore document happens to look like, and `Order` is shaped by what the app's business rules
   need. They agree today and will diverge the first time a field is renamed, denormalised, or
   migrated. The mapping layer is what makes that a one-file change instead of an app-wide one — and
   it is what makes moving off Firebase possible at all.

6. **Realtime data returns streams:** `Stream<Result<List<Order>>>`. The data source exposes
   `Stream<List<OrderModel>>` from `snapshots()`, rethrowing `FirebaseException` as `ServerException`;
   the repository maps and wraps that into `Result`, turning the exception into a `Failure` via
   `.handleError` / a `transform`. The stream reaches the BLoC through a `StreamUseCase`, never
   from the repository directly, and every BLoC that subscribes cancels in `close()`.

7. **No Firebase initialisation outside `main_*.dart`.** `Firebase.initializeApp()` is called once
   in the flavor entrypoint, before it hands off to `bootstrap()`, which calls
   `configureDependencies()` and then `runApp`.
