# Clean Architecture in Dart & Flutter project

General Clean Architecture principles (the concentric circles, the Dependency Rule, etc) come from the `clean-architecture` skill. This guide holds everything technology-shaped — framework, folder layout, the contents, naming, package imports, error handling, and a vertical slice — and **extends the skill by specifying how each of those principles takes concrete form in Dart and Flutter project**.

Read it before planning or writing any feature code.

## Clean Architecture backbone

The Clean Architecture circles collapse into three layer directories (per feature). The fourth ring — frameworks and drivers — is the third-party dependencies pinned in `pubspec.yaml` (Firebase SDK, the Flutter widget library, GetIt, etc) and the glue that configures them, which can be swapped without any inner layer changing.

**Essential concept one-liner:**
`domain/` imports only `core/` innermost ring (`failures.dart`, `result.dart`, `usecase.dart`) ·
`data/` imports `domain/` + `core/` · `presentation/` imports `domain/` + `core/` but **never**
`data/` · across features, only `presentation/` → another feature's `domain/` · only the composition
root imports every layer; `app_router.dart` reaches feature code too, but `presentation/pages/` only.

### Clean Architecture structure summary

| Clean Arch | Directory | Definitions & Constraints |
| --- | --- | --- |
| **Entities** (innermost) | `core/` | *Not* entities: the type contract every domain layer is written in. Zero business meaning. |
| **Entities** (innermost) | `features/<f>/domain/entities/` | Plain Dart business nouns and their invariants, owned by exactly one feature. |
| **Use Cases** | `features/<f>/domain/usecases/` | One class per user intent. Orchestrates entities and repository interfaces. |
| | `features/<f>/domain/repositories/` | Abstract contracts only — what the use case is written against instead of any concrete source. Declaring them inside the domain *is* the dependency inversion. |
| **Interface Adapters** (driven / machine) | `features/<f>/data/repositories/` | Implements the contract. Picks remote vs local; the only place an exception becomes a `Failure`. |
| | `features/<f>/data/models/` | DTOs shaped by the wire or the table. The model type is never named outside `data/`. |
| | `features/<f>/data/datasources/` | Gateway: dumb wrapper around one mechanism — raw `package:http` or Firebase SDK calls. Throws raw exceptions. Its signatures name models only, never an entity type. |
| | `core/infrastructure/` | Shared gateway: one of each **cross-feature** mechanism, behind an interface — `api_client.dart`. A single-feature SDK stays in that feature's data source. |
| **Interface Adapters** (driving / human) | `features/<f>/presentation/bloc/<f>/` | Intent → use case calls; entities → view state. Calls use cases **only**. |
| | `features/<f>/presentation/bloc_container/` | The only widget that resolves `serviceLocator` and provides blocs. Wraps a `child`, holds no layout. |
| | `features/<f>/presentation/pages/` | View: renders sealed state. Never imports `data/`. |
| | `features/<f>/presentation/widgets/` | Feature-scoped views. Never imports `data/`. |
| | `core/common/pages/` | Shared views with no feature of their own — `NotFoundPage`. |
| | `core/common/widgets/` | Generic views — `AppButton`, `AppInput`. No domain import, no bloc. |
| **Frameworks & Drivers** (outermost) | `pubspec.yaml` dependencies | `http`, Firebase, Flutter, get_it. Reached only through an adapter. |
| | `core/config/theme/` | Material 3 theme and the design tokens. Framework configuration, not an adapter. Never read by `domain/` or `data/`. |
| | `core/constants/` | `api_urls.dart`, `firestore_collections.dart`, `env.dart`. Read **only** by the composition root, which injects the values inward. |
| **Main** (composition root) | `main_*.dart` | ~20-line entrypoint per flavor. Builds the environment, initialises Firebase, calls `bootstrap()`. |
| | `bootstrap.dart` | Shared startup: registers dependencies, runs `MyApp`. |
| | `service_locator.dart` | The get_it instance, at the root of `lib/` beside `bootstrap.dart`. Calls one `register*Module()` per feature. |
| | `features/<name>/<name>_module.dart` | That feature's registrations, deleted with the feature. Part of the composition root, which is the only code allowed to import every layer. |
| | `core/config/router/app_router.dart` | GoRouter setup and route paths. Imports feature `presentation/pages/` and nothing deeper — never `domain/` or `data/`. |
| **Cross-cutting** | `test/` | Mirrors `lib/` one for one. |
| | `analysis_options.yaml` + import lint | Enforces the arrows mechanically. |

`core/` is not a ring. Its subdirectories sit in different rings, so read the row, not the directory
name: `core/error/failures.dart`, `core/utils/result.dart` and `core/usecases/usecase.dart` are
innermost; `core/error/exceptions.dart` and `core/infrastructure/` are outermost; `core/config/router/`
is the composition root. `usecase.dart` sits in the innermost
ring but is imported only by `domain/usecases/` — `entities/` imports nothing.


**The domain layer is pure Dart.** That is the load-bearing rule of this whole document. If a file in
`domain/` imports `package:flutter`, `cloud_firestore`, `firebase_auth`, any other pub package, or
anything from `data/` or `presentation/`, the architecture is broken — not stylistically, but actually: the business rules have
become un-testable without a device and un-portable off Firebase.

---

### The Dependency Rule, as import constraints

```
presentation/  ──imports──▶  domain/          ✅
data/          ──imports──▶  domain/          ✅
presentation/  ──imports──▶  core/            ✅  (not infrastructure/, constants/, exceptions.dart)
data/          ──imports──▶  core/            ✅  (not constants/, config/, common/)
domain/        ──imports──▶  core/            ✅  (failures.dart, result.dart, usecase.dart only)
domain/        ──imports──▶  any package      ❌  (pure Dart only — not even equatable)
presentation/  ──imports──▶  data/            ❌  (see below)
data/          ──imports──▶  presentation/    ❌
```

`presentation/` never importing `data/` is the rule most often broken by accident. A BLoC depends on
`WatchOrdersUseCase` — declared in `domain/` — and get_it hands it an instance built over
`OrderRepositoryImpl` at runtime. The BLoC never names the implementation, or even the repository.
That is dependency inversion doing its job: control flows outward at runtime, the source dependency
still points inward.

Some files import outward, and none is an exception to the Dependency Rule — all are composition
root, the outermost ring. `main_*.dart`, `bootstrap.dart`, `service_locator.dart` and the
per-feature `*_module.dart` files import every layer; they exist for nothing else.
`core/config/router/app_router.dart` imports feature `presentation/pages/` to build the route
table, and nothing else in `core/` may. A feature module's address inside its feature is a filing
convenience; it does not put it in that feature's rings.

Inside a feature, `serviceLocator` is read in `presentation/bloc_container/` and nowhere
else. The router builds pages with plain constructor arguments; pages and widgets never
touch `serviceLocator`.

---

### The point of inversion

```
features/orders/domain/repositories/order_repository.dart       abstract interface class OrderRepository   ← the contract
features/orders/data/repositories/order_repository_impl.dart    class OrderRepositoryImpl implements ...   ← the fulfilment
```

Control flows outward at runtime, but the use case's *import* points at `domain/`. Every crossing
of the data boundary works this way.

## Clean Architecture directory structure

Feature-first: features are top-level, layers nest inside them.

```
lib/
├── main_dev.dart                      # flavor entrypoint → bootstrap()
├── main_prod.dart
├── bootstrap.dart                     # shared startup: DI + runApp
├── service_locator.dart               # the get_it instance + setup entrypoint
├── core/                              # Shared across all features
│   ├── common/
│   │   ├── pages/                     # NotFoundPage, etc.
│   │   └── widgets/                   # AppButton, AppInput
│   ├── config/
│   │   ├── router/app_router.dart     # GoRouter setup + route paths
│   │   ├── theme/app_theme.dart       # Light & dark Material 3 theme + design tokens
│   │   └── translations/              # l10n arb files + generated locale keys
│   ├── constants/
│   │   ├── api_urls.dart
│   │   ├── firestore_collections.dart # collection names — injected, never imported by data/
│   │   └── env.dart                   # flavors, base URLs, feature flags
│   ├── error/
│   │   ├── failures.dart              # Domain-layer failures (Result) — innermost ring
│   │   └── exceptions.dart            # Data-layer exceptions — outermost ring, data/ only
│   ├── infrastructure/                # http, Firebase & co — one file per mechanism
│   │   ├── api_client.dart
│   │   ├── network_info.dart
│   │   └── secure_storage.dart
│   ├── usecases/
│   │   └── usecase.dart               # Base UseCase<T, P> + StreamUseCase<T, P>
│   └── utils/
│       └── result.dart                # sealed Result<T> — Ok | Err
│
└── features/
    └── auth/                          # One folder per feature
        ├── auth_module.dart           # this feature's get_it registrations
        ├── data/                      ← DATA LAYER
        │   ├── datasources/
        │   │   └── auth_remote_data_source.dart  # Raw API calls (http)
        │   ├── models/
        │   │   └── user_model.dart    # Map ⇄ entity serialization
        │   └── repositories/
        │       └── auth_repository_impl.dart  # Implements domain contract
        │
        ├── domain/                    ← DOMAIN LAYER (pure Dart)
        │   ├── entities/
        │   │   └── user.dart          # Business object, no JSON
        │   ├── repositories/
        │   │   └── auth_repository.dart  # Abstract contract
        │   └── usecases/
        │       └── login_usecase.dart # One file per use case
        │
        └── presentation/              ← PRESENTATION LAYER
            ├── bloc/auth/
            │   ├── auth_bloc.dart
            │   ├── auth_event.dart
            │   └── auth_state.dart
            ├── bloc_container/
            │   └── auth_bloc_container.dart  # BlocProvider + serviceLocator lookups
            ├── pages/
            │   ├── login_page.dart
            │   └── signup_page.dart
            └── widgets/               # Feature-scoped widgets
```

### Clean Architecture Rules

| Layer | Can depend on | Cannot depend on |
| --- | --- | --- |
| **domain** | `core/` — `failures.dart`, `result.dart`, `usecase.dart` only | data, presentation, Flutter SDK, any pub package |
| **data** | domain; `core/` — not `constants/`, `config/`, `common/` | presentation |
| **presentation** | domain (via BLoC); `core/` — not `infrastructure/`, `constants/`, `exceptions.dart` | data directly |

- **Entities** → plain Dart objects, no serialization methods
- **Models** → extend their entity and **must** own serialization: `fromMap` / `toMap` on this
  stack, `fromJson` / `toJson` when the wire is JSON. The entity never carries either.
- **Use cases** → one per business action, return `Result<T>`
- **Repository contract** → lives in domain, implemented in data
- **BLoC/Cubit** → **must** call use cases only. A repository, data source or service in a BLoC
  constructor is a Dependency Rule violation, not a shortcut — wrap it in a use case, streams included

### Admission criteria for `core/`

Something belongs in `core/` when it carries **zero business meaning** and is either (a) used by two
or more features, or (b) app-wide with no feature of its own. Admission says only that a thing is
shared; it never says which ring it lands in — file it by its row in the summary table:
`failures.dart`, `result.dart` and `usecase.dart` are the innermost type contract every domain layer
is written in; `exceptions.dart` and `infrastructure/` are outermost; `config/router/` is the
composition root; `config/theme/`, `config/translations/` and `constants/` are framework
configuration.

Business meaning never earns admission. Two features sharing an entity are one feature — split the
meaning-free part into `core/` and leave the entity in the feature that owns it.

Do **not** put a thing in `core/` because it might be shared later. Move it there on the second use,
not in anticipation of one. A `core/` that accumulates one-feature helpers becomes the junk drawer
that feature-first was meant to eliminate.

### The definition of a feature

**A feature is a functional capability, not a screen.** This is the single most common way a
feature-first project goes wrong: someone creates `order_list/`, `order_detail/`, and `place_order/` as three
sibling features, and then the same `Order` entity, the same DTO, and the same repository get duplicated
or arbitrarily assigned to one of them.

Ask: *what can the user accomplish?* `orders`, `auth`, `catalog`, `shipments` — those are
features. `order_list_screen` is a page inside `orders/presentation/pages/`.

A feature owns exactly one coherent set of entities. If two "features" share an entity, they are one
feature.

### Cross-feature dependencies

Allowed, but only presentation→domain and only downhill: `shipments/presentation/` may import
`orders/domain/entities/order.dart` to show which order a shipment belongs to. Never import another
feature's `data/` or `presentation/`. If two features import each other's domain, they are one
feature, or the shared part belongs in `core/`.

---

### Adding a New Feature

Build inside-out — the order below is the order to write the files in. Starting at `data/` shapes the
entity around the wire.

```
lib/features/orders/
├── domain/                                       # 1. innermost, pure Dart
│   ├── entities/order.dart
│   ├── repositories/order_repository.dart
│   └── usecases/get_orders_usecase.dart
├── data/                                         # 2. fulfils the domain contract
│   ├── datasources/order_remote_data_source.dart
│   ├── models/order_model.dart
│   └── repositories/order_repository_impl.dart
├── presentation/                                 # 3. drives the use cases
│   ├── bloc/orders/
│   ├── bloc_container/orders_bloc_container.dart
│   ├── pages/order_list_page.dart
│   └── widgets/order_card.dart
└── orders_module.dart                            # 4. wires the three together
```

Adding the feature to the app is one `registerOrdersModule()` line in `service_locator.dart`.
That's it — and deleting the feature is deleting this folder and that line.

---

## Naming conventions

| Artifact | File | Class | Layer |
| --- | --- | --- | --- |
| Entity | `order.dart` | `Order` | `features/<f>/domain/entities/` |
| Repository contract | `order_repository.dart` | `OrderRepository` (`abstract interface class`) | `features/<f>/domain/repositories/` |
| Use case | `get_orders_usecase.dart` | `GetOrdersUseCase` | `features/<f>/domain/usecases/` |
| DTO / model | `order_model.dart` | `OrderModel extends Order` | `features/<f>/data/models/` |
| Remote data source | `order_remote_data_source.dart` | `OrderRemoteDataSource` + `...Impl` | `features/<f>/data/datasources/` |
| Local data source | `order_local_data_source.dart` | `OrderLocalDataSource` + `...Impl` | `features/<f>/data/datasources/` |
| Repository impl | `order_repository_impl.dart` | `OrderRepositoryImpl` | `features/<f>/data/repositories/` |
| BLoC | `order_list_bloc.dart` | `OrderListBloc` | `features/<f>/presentation/bloc/<f>/` |
| BLoC event | `order_list_event.dart` | `OrderListEvent` (sealed) + `OrdersRequested` | `features/<f>/presentation/bloc/<f>/` |
| BLoC state | `order_list_state.dart` | `OrderListState` (sealed) + `OrderListLoaded` | `features/<f>/presentation/bloc/<f>/` |
| BLoC container | `orders_bloc_container.dart` | `OrdersBlocContainer` | `features/<f>/presentation/bloc_container/` |
| Page | `order_list_page.dart` | `OrderListPage` | `features/<f>/presentation/pages/` |
| Widget | `order_card.dart` | `OrderCard` | `features/<f>/presentation/widgets/` |
| Failure | `failures.dart` | `ServerFailure`, `NetworkFailure`, `CacheFailure`, `AuthFailure`, `ValidationFailure`, `UnexpectedFailure` | `core/error/` |
| Result | `result.dart` | `Result<T>` (sealed) + `Ok`, `Err` | `core/utils/` |
| Exception | `exceptions.dart` | `ServerException`, `CacheException` | `core/error/` |

Rules that are not obvious from the table:

- **Use cases are named as verb phrases**, not nouns: `GetOrdersUseCase`, `PlaceOrderUseCase`,
  `SignOutUseCase`. One class, one public method, and that method is `call` so the use case is
  invocable like a function.
- **Events are past-tense facts, states are conditions.** `OrdersRequested` / `OrderCancelled` — things that
  happened. `OrderListLoading` / `OrderListLoaded` / `OrderListFailure` — how things are.
- Suffix `Impl` appears **only** in `data/`. If you have written `SomethingImpl` in `domain/` or
  `presentation/`, something is in the wrong folder.
- Package imports use `package:storefront/...` — the pubspec package name is `storefront`, notwithstanding the
  directory name.

---

## Implementation overview

### 1. Entities — innermost ring

#### `core/`

**Not entities** — the type contract every domain layer is written in. Zero business
meaning: delete every feature and it still compiles. Keep it under ~10 files. Only
`core/error/failures.dart`, `core/usecases/` and `core/utils/` are this innermost-ring
kind; `core/infrastructure/` and `core/common/` share the directory but sit in the
Interface Adapters ring, and `core/config/` in the outermost one — none of the three is
ever imported by `domain/`. `core/error/` itself straddles the two: `failures.dart` is
the domain's failure vocabulary, while `exceptions.dart` is a data-layer artifact —
thrown below the repository, caught inside it, and never named by `domain/`.

```dart
sealed class Failure           // + ServerFailure, NetworkFailure, CacheFailure
sealed class Result<T>         // + Ok<T>, Err<T>
abstract interface class UseCase<T, P>         // Future<Result<T>> call(P params)
abstract interface class StreamUseCase<T, P>   // Stream<Result<T>> call(P params)
final class NoParams
```

> Test for `core/`: **does it have business meaning?** If yes, it belongs to a feature.
> Anti-patterns seen in the wild: `core/blocs/theme` (app state in the innermost ring),
> `core/params/sign_in_params.dart` (one use case's input made global),
> `core/clients/http_client.dart` (a raw `http` Client loose in `core/` — it belongs behind an
> interface in `core/infrastructure/`).

#### `features/<feature>/domain/entities/`

Business nouns and their invariants. Pure Dart. Owned by exactly one feature.
No `flutter`, no pub packages, no JSON, no `.g.dart`. `==` and `hashCode` are written by hand. Derived rules live on the entity — `Booking.isCancellable`,
`Money.operator +` — never in a service class.

```dart
class User     { final UserId id; final Email email; }
class Money     // value object, arithmetic on it
class Booking   // bool get isCancellable
```

---

### 2. Use Cases — application rules

#### `features/<feature>/domain/usecases/`

One class per action, a single `call()`. Validation and orchestration across contracts.
The `Params` class sits beside it, never in a global `core/params`.

```dart
class LoginUseCase implements UseCase<User, LoginParams>  // repo + analytics injected
class LoginParams
```

#### `features/<feature>/domain/repositories/`

**Abstract contracts only** — what the use case is written against instead of any concrete source. Declared by the
inner layer, implemented by the outer one: that inversion is what makes `data/ → domain/`
at compile time while control flows `domain → data` at runtime.

```dart
abstract interface class AuthRepository       // Future<Result<User>> login(...)

// "Repository" is just the most common contract. Others belong here too:
abstract interface class PaymentGateway
abstract interface class Clock
abstract interface class NotificationSender
```

**Why two folders?** A use case is a *concrete algorithm you own and execute*; a
repository interface is a *declaration of need someone else fills*. They differ in
cardinality (many use cases, one repository), in reason to change (business rules vs
data needs), and the interface is the seam your tests fake.

---

### 3. Interface Adapters — driven side (`data/`, `core/infrastructure/`)

#### `features/<feature>/data/repositories/`

Implements the contract, maps DTO → entity, and is the **only** place an exception becomes a
`Failure`. It takes the data sources its feature actually declares — one is the common case.

```dart
final class AuthRepositoryImpl implements AuthRepository
// takes AuthRemoteDataSource
```

When a feature needs an offline fallback, add the second source to that feature's
`datasources/` and let the repository choose between them — or, when the fallback is a whole
alternative backing store, write a second class against the same contract
(`LocalAuthRepository implements AuthRepository`) and pick one in the injection module.

#### `features/<feature>/data/models/`

DTOs shaped by the wire or the table. Serialization — `fromMap`/`toMap` against Firestore,
`fromJson`/`toJson` against a JSON API — and any codegen live here, and so does Model ↔ Entity
translation: `fromEntity` in, and nothing out — the model **extends** its entity, so it already *is*
one and the repository simply upcasts. (Write a `toEntity` only for the rare DTO whose shape makes
extension impossible.) **The model type is never named outside `data/`** — the instance does cross
the boundary, but only ever typed as its entity, so nothing above `data/` can call `toMap` or know
the wire format. An entity that grows a serialization method has broken the innermost ring.

```dart
final class UserModel extends User   // fromMap / toMap / fromEntity
// any generated .g.dart lands beside it here, and must never appear under domain/
```

#### `features/<feature>/data/datasources/`

A thin, dumb wrapper around **one** mechanism, returning models and throwing freely —
no `Result`, no `Failure`. Abstract + `Impl` so the repository can be unit-tested with fakes.

```dart
abstract interface class AuthRemoteDataSource   // Future<UserModel> login(...)
final class AuthRemoteDataSourceImpl            // FirebaseAuth, or ApiClient from core/infrastructure/
```

#### `core/infrastructure/`

Holds the mechanisms **shared across features** — there must be exactly one auth-token store,
one connectivity stream, one configured HTTP client — each behind an interface, so a data source
that reaches across features names the contract rather than the SDK. It is the opposite ring from
the rest of `core/`: `core/error/` and `core/utils/` are pure Dart the domain imports, while
`core/infrastructure/` *is* `package:http` and the Firebase SDKs. Only `data/` may import it —
plus the feature modules, which construct the implementations they register, the
same composition-root exception that lets those modules see every other layer. `domain/` and
`presentation/` never name it.

A mechanism used by **one** feature does not belong here. A feature's data source *is* the
interface adapter for its framework, so `OrderRemoteDataSourceImpl` takes `FirebaseFirestore`
directly — wrapping it in another interface buys no testability, since the abstract
`OrderRemoteDataSource` is already the seam the repository's tests fake. What matters is that
the SDK type stops there: see [Firebase rules](tech-stack.md#firebase-rules) rule 2.

One file per mechanism, each a contract plus its implementation. Add each on its second
consumer, not in anticipation of one — the same rule that governs the rest of `core/`:

```dart
// api_client.dart — the base URL is injected; nothing here imports core/constants/
abstract interface class ApiClient {}
final class HttpApiClient implements ApiClient {
  const HttpApiClient(this._client, this._baseUrl);
  final http.Client _client;
  final String _baseUrl;
}

// network_info.dart
abstract interface class NetworkInfo {}       // Stream<bool> get onConnectivityChanged
final class ConnectivityNetworkInfo implements NetworkInfo {}

// secure_storage.dart
abstract interface class SecureStorage {}     // the one auth-token store
final class KeychainSecureStorage implements SecureStorage {}
```

Cross-cutting HTTP concerns — auth headers, token refresh, retry, logging — are composed
inside `HttpApiClient`; `package:http` has no interceptor pipeline, so wrap the `Client`
rather than reaching for one.

---

### 4. Interface Adapters — driving side (`presentation/`, `core/common/`)

#### `features/<feature>/presentation/bloc/`

Turns intent into use case calls and entities into view state. Calls **use cases only** — a
repository injected "just to read a stream" is the most common way this rule is broken —
never a repository, never an `ApiClient`, never a `UserModel`. The last place a decision is made.

```dart
class AuthBloc extends Bloc<AuthEvent, AuthState>   // LoginUseCase injected
sealed class AuthState    // AuthInitial, AuthLoading, Authenticated(User), AuthError(String)
```

**Why `data/` and `presentation/` are two folders:** they are the two sides of one ring.
`presentation/` is the *driving* adapter (it calls inward, adapting domain ↔ human);
`data/` is the *driven* adapter (it is called, adapting domain ↔ machine). Their only
shared vocabulary is the domain entity — which is what lets you swap the backend without
opening a widget, and redesign the UI without opening a model.

#### `features/<feature>/presentation/bloc_container/`

One widget per feature whose whole job is `BlocProvider` / `MultiBlocProvider` around a `child`.
It is the only file in the feature that reads `serviceLocator`, so pages and widgets stay
constructible in a widget test with a fake bloc. No layout, no `BlocBuilder`.

```dart
class AuthBlocContainer extends StatelessWidget   // final Widget child;
// BlocProvider(create: (_) => serviceLocator<AuthBloc>(), child: child)
```

#### `features/<feature>/presentation/pages/` + `widgets/`

Layout and rendering. A page reads one state with `BlocBuilder` and switches over it —
loading, error, empty, loaded — mapping each to a widget.

> Working test: **if you'd want to unit-test it, it's in the wrong file.** Currency
> formatting, "show retry when the failure is a network failure", pluralization — those
> belong in the bloc.

#### `core/common/widgets/`, `core/common/pages/`

```dart
class AppButton / AppInput / EmptyView / ErrorView / AppShimmer   // core/common/widgets/
class NotFoundPage                                               // core/common/pages/
// tokens — AppColors, AppSpacing, AppTextStyles — live in core/config/theme/
```

Promotion rule: a widget stays in the feature until a **second feature wants it** — then
promote it to `core/common/widgets/` and strip the business meaning from its name.
`ProductCard` never gets promoted; the `AppCard` inside it does.

---

### 5. Frameworks & Drivers — outermost ring

Frameworks and tools, plus the glue that configures them. Nothing inward imports it, with one
exception of ring bookkeeping rather than of the rule: `pages/` and `widgets/` *are* Flutter widgets,
so they already stand on this ring even though §4 files them with the driving adapter. Reading the
theme tokens and the generated locale keys from a widget is a same-ring import, not an outward one.
`bloc/` and everything inward of it touches neither.

| Folder | May import | The rule that keeps it honest |
| --- | --- | --- |
| `pubspec.yaml` dependencies | — | `http`, Firebase, Flutter, get_it. Not authored here; reached only through an adapter. |
| `core/config/router/` | feature `presentation/pages/` | `app_router.dart` — GoRouter, route paths, guards. Composes; no rules. |
| `core/config/theme/` | Flutter | `app_theme.dart` — Material 3 light & dark, plus the `AppColors` / `AppSpacing` / `AppTextStyles` tokens. Read by `bootstrap.dart` and by `pages/` / `widgets/` / `core/common/widgets/` — the only feature code on this ring. Never by `bloc/`, `domain/` or `data/`. |
| `core/config/translations/` | Flutter | Generated locale keys. Read by `pages/` / `widgets/` on the same ring; strings are chosen there, never in `bloc/` or the domain. |
| `core/constants/` | nothing | `api_urls.dart`, `firestore_collections.dart`, `env.dart`, flags. Read only by the composition root — never by `data/`. No secrets in git. |
| `service_locator.dart`, `features/<name>/<name>_module.dart` | everything (it composes) | The get_it instance at the root of `lib/`, plus one module per feature living in that feature. |

#### `core/config/`, `core/constants/`

```dart
class AppTheme / class AppColors / class AppSpacing / class AppTextStyles  // core/config/theme/
final appRouter = GoRouter(...) / class AppRoutes                          // core/config/router/
class AppBlocObserver                                                      // bootstrap.dart
class ApiUrls / class Env / class FeatureFlags                             // core/constants/

// l10n arb files → generated locale keys under core/config/translations/
// context.l10n.insufficientFunds   ← strings chosen here, never in the domain
```

`core/constants/` is the outermost ring, so nothing inward reads it. A data source that
needs a base URL, and `HttpApiClient` itself, receive it as a constructor argument that the
injection module supplies from `ApiUrls` / `Env`. `data/` importing `api_urls.dart` is a
source dependency pointing outward — the Dependency Rule violation, in miniature — and the
fix is always injection, never a second copy of the constant.

Routing lives in `core/config/router/`, not the domain, because navigation is a delivery
mechanism: the same use cases must run from a widget test, a deep link, or a headless isolate.
`app_router.dart` is the only legal importer of feature code inside `core/`; nothing else
under `core/config/` or `core/constants/` may reach into a feature.

---

### 6. Main — the composition root

```dart
// main_prod.dart          → ensureInitialized, Firebase.initializeApp, bootstrap(Env.prod)
// bootstrap.dart          → configureDependencies, runApp
// service_locator.dart    → final serviceLocator = GetIt.instance; calls one register*Module() per feature
// features/auth/auth_module.dart
//                         → registerFactory(AuthBloc), registerLazySingleton for use cases,
//                           repository (bound to its interface) and datasources.
//                           Reads ApiUrls / Env here and passes the values in as arguments —
//                           this is the only ring allowed to name core/constants/.
```

Registration is hand-written get_it.
The composition root is the only code allowed to import every layer, because only it
knows which implementation satisfies which contract. Keep **one module per feature** so
deleting a feature means deleting its module and one line here.

---

### 7. Cross-cutting

#### `test/` mirrors `lib/` one for one

```
test/features/auth/domain/usecases/login_usecase_test.dart      → pure dart test, no Flutter
test/features/auth/data/repositories/auth_repository_impl_test.dart → fake datasources, no HTTP
test/features/auth/presentation/bloc/auth/auth_bloc_test.dart   → bloc_test + fake use case
```

Many fast domain tests, few slow widget tests. The shape of the tree is the proof the
layering works.

#### Enforce the arrows mechanically

```yaml
# analysis_options.yaml — dart_code_metrics / import_lint
banned-imports:
  # domain/ is pure Dart: no pub package, no SDK, no sibling layer, and from core/
  # only the innermost ring — failures.dart, result.dart, usecase.dart.
  - path: "lib/features/**/domain/**"
    deny: ["package:flutter/**", "package:http/**", "package:cloud_firestore/**",
           "package:equatable/**", "package:freezed_annotation/**",
           "**/data/**", "**/presentation/**",
           "**/core/config/**", "**/core/common/**", "**/core/infrastructure/**",
           "**/core/constants/**", "**/core/error/exceptions.dart",
           "**/service_locator.dart", "**/*_module.dart"]

  # presentation/ may reach the locator — bloc_container/ looks blocs up there —
  # but never a module, which is Main and imports every layer.
  - path: "lib/features/**/presentation/**"
    deny: ["**/data/**", "**/core/infrastructure/**", "**/core/constants/**",
           "**/core/error/exceptions.dart", "**/*_module.dart"]

  # data/ is an adapter: it never reaches outward for configuration.
  - path: "lib/features/**/data/**"
    deny: ["**/presentation/**", "**/core/constants/**",
           "**/core/config/**", "**/core/common/**",
           "**/service_locator.dart", "**/*_module.dart"]

  # core/ straddles two rings, so it is linted per directory, never as a whole.
  # Innermost ring — pure Dart, no packages, safe for domain/ to import.
  # core/error/ is split by file: failures.dart is inner, exceptions.dart is not.
  - path: "lib/core/error/failures.dart"
    deny: ["package:flutter/**", "package:equatable/**", "**/features/**",
           "**/core/config/**", "**/core/common/**", "**/core/infrastructure/**",
           "**/core/error/exceptions.dart"]
  - path: "lib/core/usecases/**"
    deny: ["package:flutter/**", "package:equatable/**", "**/features/**",
           "**/core/config/**", "**/core/common/**", "**/core/infrastructure/**"]
  - path: "lib/core/utils/**"
    deny: ["package:flutter/**", "package:equatable/**", "**/features/**",
           "**/core/config/**", "**/core/common/**", "**/core/infrastructure/**"]

  # Outermost ring — Flutter and the SDKs are the point here; feature code is not.
  - path: "lib/core/common/**"
    deny: ["**/features/**"]
  - path: "lib/core/constants/**"
    deny: ["package:flutter/**", "**/features/**", "**/core/**"]
  - path: "lib/core/infrastructure/**"
    deny: ["**/features/**", "**/core/constants/**"]
  - path: "lib/core/error/exceptions.dart"
    deny: ["package:flutter/**", "**/features/**", "**/core/error/failures.dart"]
  - path: "lib/core/config/theme/**"
    deny: ["**/features/**"]
  - path: "lib/core/config/translations/**"
    deny: ["**/features/**"]

  # The composition root — the only ring that may read core/constants/, and the only
  # one that may import every layer. main_*.dart, bootstrap.dart, service_locator.dart
  # and the feature modules are all of it; nothing else in lib/ gets an empty deny list.
  - path: "lib/main_*.dart"
    deny: []
  - path: "lib/bootstrap.dart"
    deny: []

  # The rest of the composition root, pinned to the files that own it. A module sits
  # in its feature but belongs to Main; no layer inside that feature may import it.
  # The router builds the route table from pages only — never data/ or domain/.
  - path: "lib/core/config/router/app_router.dart"
    deny: ["**/features/*/data/**", "**/features/*/domain/**"]
  - path: "lib/service_locator.dart"
    deny: []
  - path: "lib/features/*/*_module.dart"
    deny: []
```

Brace globs (`{a,b}`) are not portable across these linters — write one entry per path, as above.

Without this, the structure rots in code review within a quarter. ntminhdn's template
achieves the same guarantee with real Dart packages (`domain/`, `data/`, `app/` each with
its own `pubspec.yaml`) — stronger, but far more ceremony. Reach for it when the team is
bigger than four developers.

---

### 8. Cautions from the reviewed templates

| Pattern seen | Why it hurts |
| --- | --- |
| `features/{data,domain,presentation}` with no feature folders | Layer-first at scale: every datasource of every feature lands in one bucket. |
| `product_entity.g.dart` under `domain/` | Serialization codegen in the innermost ring — the domain now knows JSON. |
| `core/blocs/theme`, `core/blocs/translate` | Application state parked in the innermost ring. |
| `core/params/sign_in_params.dart` | One use case's input made globally visible. |
| `core/clients/http_client.dart`, `core/databases/api/firestore_consumer.dart` | A raw SDK loose in `core/`, importable from anywhere. It belongs behind an interface in `core/infrastructure/`, which only `data/` imports. |
| A "theme" feature with entity + repository + 2 use cases | Over-application: a preference toggle is a `SharedPreferences` call behind a cubit. |
| `core/domain/entities/user.dart` | A shared kernel that becomes the place every ambiguous entity lands. Put a shared entity in the feature that owns its lifecycle. |

## Implementation vertical slice

The `orders` feature, traced end to end as skeletons — every file at its real path, with the
members that carry the layering. This is the reference shape; new features copy it.

### `features/orders/domain/entities/order.dart`

Pure Dart, with no package imports at all — value equality is written by hand.

```dart
enum OrderStatus { placed, paid, shipped, delivered, cancelled }

class Order {   // not `final`: OrderModel extends it
  final String id, reference;
  final OrderStatus status;
  final DateTime placedAt;
  final List<OrderLine> lines;
  final String? trackingNumber;

  Money get total;         // enterprise business rule: the total is derived, never stored
  bool get isCancellable;  // placed or paid, and not yet shipped
}
```

`OrderLine` and `Money` live beside it in `features/orders/domain/entities/`. Both carry business
meaning, so neither may move to `core/` — and a second feature needing `Money` does not earn it a
promotion: by the definition above, the two features are one.

### `features/orders/domain/repositories/order_repository.dart`

The contract, expressed entirely in domain terms — `Order`, `Result`, `Failure` — with no hint
of Firestore.

```dart
abstract interface class OrderRepository {
  Stream<Result<List<Order>>> watchOrders(String customerId);
  Future<Result<Order>> getOrder(String id);
  Future<Result<void>> placeOrder(Order order);
  Future<Result<void>> cancelOrder(String id);   // a status change, never a delete
}
```

### `core/usecases/usecase.dart`

```dart
abstract interface class UseCase<Type, Params> {
  Future<Result<Type>> call(Params params);
}

/// The same contract for a continuous read. A repository stream is never handed to a
/// BLoC directly — it reaches one through a `StreamUseCase`.
abstract interface class StreamUseCase<Type, Params> {
  Stream<Result<Type>> call(Params params);
}

/// For use cases that take no arguments: `await signOut(NoParams())`.
final class NoParams {
  const NoParams();

  @override
  bool operator ==(Object other) => other is NoParams;

  @override
  int get hashCode => 0;
}
```

### `features/orders/domain/usecases/place_order_usecase.dart`

```dart
final class PlaceOrderUseCase implements UseCase<void, PlaceOrderParams> {
  const PlaceOrderUseCase(this._repository);
  final OrderRepository _repository;

  // Rejects an order with no lines and one whose total is not positive — application
  // business rules, returned as ValidationFailure — then delegates to _repository.placeOrder.
  Future<Result<void>> call(PlaceOrderParams params);
}

final class PlaceOrderParams { final Order order; }
```

Note the absence of any DI annotation. Nothing in the file names get_it, so the use case is
constructed by hand in a test and wired in `orders_module.dart` in the app:
`serviceLocator.registerLazySingleton(() => PlaceOrderUseCase(serviceLocator()));`.

### `features/orders/domain/usecases/watch_orders_usecase.dart`

The continuous read, wrapped so the BLoC never names `OrderRepository`.

```dart
final class WatchOrdersUseCase implements StreamUseCase<List<Order>, WatchOrdersParams> {
  const WatchOrdersUseCase(this._repository);
  final OrderRepository _repository;

  // Delegates to _repository.watchOrders; sorts newest-first before emitting.
  Stream<Result<List<Order>>> call(WatchOrdersParams params);
}

final class WatchOrdersParams { final String customerId; }
```

### `features/orders/domain/usecases/cancel_order_usecase.dart`

The intent behind `OrderCancelled`. It reads the order first, so the `isCancellable`
invariant is enforced in the domain rather than trusted from the UI.

```dart
final class CancelOrderUseCase implements UseCase<void, CancelOrderParams> {
  const CancelOrderUseCase(this._repository);
  final OrderRepository _repository;

  // Loads the order via _repository.getOrder; rejects it with a ValidationFailure when
  // isCancellable is false, otherwise delegates to _repository.cancelOrder.
  Future<Result<void>> call(CancelOrderParams params);
}

final class CancelOrderParams { final String orderId; }
```

### `features/orders/data/models/order_model.dart`

The DTO. Extends the entity so it *is* a `Order` wherever one is needed, and adds serialisation.
No `cloud_firestore` import — see [Firebase rules](tech-stack.md#firebase-rules) rule 1 in `tech-stack.md`.

```dart
final class OrderModel extends Order {
  factory OrderModel.fromMap(Map<String, dynamic> map, String id);
  factory OrderModel.fromEntity(Order order);
  Map<String, dynamic> toMap();   // the document id is the key, never a field
}
```

### `features/orders/data/datasources/order_remote_data_source.dart`

The only file in the feature that knows Firebase exists. Every method wraps its Firestore call
and rethrows `FirebaseException` as `ServerException` — the Firebase type stops here.

```dart
abstract interface class OrderRemoteDataSource {
  Stream<List<OrderModel>> watchOrders(String customerId);
  Future<OrderModel> getOrder(String id);
  Future<void> placeOrder(OrderModel order);
  Future<void> cancelOrder(String id);
}

final class OrderRemoteDataSourceImpl implements OrderRemoteDataSource {
  const OrderRemoteDataSourceImpl(this._firestore, this._collection);
  final FirebaseFirestore _firestore;
  final String _collection;   // never imported — `orders_module.dart` passes the name in
}
```

The collection name arrives as a constructor argument. `data/` may not import
`core/constants/firestore_collections.dart`; the composition root reads it and injects the value.

### `features/orders/data/repositories/order_repository_impl.dart`

Where exceptions become values. This class is the boundary.

```dart
final class OrderRepositoryImpl implements OrderRepository {
  const OrderRepositoryImpl(this._remote);
  final OrderRemoteDataSource _remote;

  // Streams map to Ok and handleError to Err; the future-returning methods
  // all go through _guard, which is the single try/catch in the feature.
  Future<Result<T>> _guard<T>(Future<T> Function() action);
  Failure _toFailure(Object e);   // ServerException → ServerFailure, etc.
}
```

### `features/orders/presentation/bloc/orders/order_list_event.dart`

```dart
sealed class OrderListEvent extends Equatable
final class OrdersRequested extends OrderListEvent { final String customerId; }
final class OrderCancelled   extends OrderListEvent { final String orderId; }
```

### `features/orders/presentation/bloc/orders/order_list_state.dart`

```dart
sealed class OrderListState extends Equatable
final class OrderListInitial extends OrderListState
final class OrderListLoading extends OrderListState
final class OrderListLoaded  extends OrderListState { final List<Order> orders; }
final class OrderListFailure extends OrderListState { final String message; }
```

### `features/orders/presentation/bloc/orders/order_list_bloc.dart`

Imports `domain/usecases/` only. It never names `OrderRepository`, let alone
`OrderRepositoryImpl` or Firestore.

```dart
final class OrderListBloc extends Bloc<OrderListEvent, OrderListState> {
  OrderListBloc(this._watchOrders, this._cancelOrder);
  final WatchOrdersUseCase _watchOrders;
  final CancelOrderUseCase _cancelOrder;

  // OrdersRequested → emit.forEach over _watchOrders(...), switching Ok/Err into
  //                   OrderListLoaded / OrderListFailure (the switch is exhaustive).
  // OrderCancelled  → await _cancelOrder; emit only on Err, since the stream re-emits.
  // No close() override: emit.forEach binds the subscription to the handler, so Bloc.close()
  // tears it down.
}
```

### `features/orders/presentation/bloc_container/orders_bloc_container.dart`

The only place `serviceLocator` is touched. Provides the bloc around a `child` and holds no layout.

```dart
class OrdersBlocContainer extends StatelessWidget {
  const OrdersBlocContainer({required this.customerId, required this.child, super.key});
  final String customerId;
  final Widget child;

  // BlocProvider(
  //   create: (_) => serviceLocator<OrderListBloc>()..add(OrdersRequested(customerId)),
  //   child: child,
  // )
}
```

### `features/orders/presentation/pages/order_list_page.dart`

Layout and rendering only — no business logic, no `serviceLocator`. `app_router.dart` builds
it with plain constructor arguments, so a widget test wraps `OrderListLayout` in a fake-bloc
provider instead.

```dart
class OrderListPage extends StatelessWidget {
  const OrderListPage({required this.customerId, super.key});
  final String customerId;

  // OrdersBlocContainer(customerId: customerId, child: const OrderListLayout())
}

class OrderListLayout extends StatelessWidget {
  // BlocBuilder switches the sealed state: initial/loading → spinner,
  // loaded-empty → placeholder, loaded → ListView of OrderCard, failure → message.
}
```

---

## Package imports

Within a feature, relative imports are fine and keep the slice portable. Across features and into
`core/`, always use `package:storefront/...`. Never reach into another feature with `../../`.

---

## Error handling

### Why `Result<T>` and not exceptions

Dart has no checked exceptions. A repository that returns `Future<Order>` and throws on failure compiles
perfectly at every call site that forgot to handle the failure — and then crashes in production. That
is exactly the class of bug layering exists to prevent, so failures are made part of the type.

### The `Result` type

`core/utils/result.dart` — write this once, exactly as below. It is the type the Flutter team ships in
their own Compass architecture sample, adapted to carry our domain `Failure` rather than a raw
`Exception`.

```dart
import 'package:storefront/core/error/failures.dart';

/// Wraps the outcome of a fallible operation.
///
/// Evaluate with an exhaustive switch:
/// ```dart
/// switch (result) {
///   case Ok(:final value): print(value);
///   case Err(:final failure): print(failure.message);
/// }
/// ```
sealed class Result<T> {
  const Result();

  const factory Result.ok(T value) = Ok._;
  const factory Result.err(Failure failure) = Err._;
}

final class Ok<T> extends Result<T> {
  const Ok._(this.value);
  final T value;

  @override
  String toString() => 'Result<$T>.ok($value)';
}

final class Err<T> extends Result<T> {
  const Err._(this.failure);
  final Failure failure;

  @override
  String toString() => 'Result<$T>.err($failure)';
}
```

Because `Result` is `sealed`, a `switch` over it must handle both branches or the analyzer rejects it.
That guarantee is the whole point — do not defeat it by adding a `default:` clause or an
`isOk`/`valueOrNull` convenience getter that lets callers skip the failure branch.

### The `Failure` hierarchy

`core/error/failures.dart`:

```dart
sealed class Failure {
  const Failure(this.message);
  final String message;

  @override
  bool operator ==(Object other) =>
      identical(this, other) ||
      other is Failure && runtimeType == other.runtimeType && message == other.message;

  @override
  int get hashCode => Object.hash(runtimeType, message);
}

final class ServerFailure extends Failure {
  const ServerFailure(super.message);
}

final class NetworkFailure extends Failure {
  const NetworkFailure([super.message = 'No internet connection']);
}

final class CacheFailure extends Failure {
  const CacheFailure(super.message);
}

final class AuthFailure extends Failure {
  const AuthFailure(super.message);
}

final class ValidationFailure extends Failure {
  const ValidationFailure(super.message);
}

final class UnexpectedFailure extends Failure {
  const UnexpectedFailure([super.message = 'Something went wrong']);
}
```

`Failure` is a **domain** concept and carries no stack traces, no HTTP codes, no `FirebaseException`.
It is what the UI is allowed to know about what went wrong.

### The translation rule

```
Firestore SDK  ──throws──▶  FirebaseException
data source    ──catches, rethrows as──▶  ServerException / CacheException   (core/error/exceptions.dart)
repository     ──catches, returns──▶  Result.err(ServerFailure(...))
use case       ──passes through──▶  Result<T>
BLoC           ──switches, emits──▶  OrderListFailure(failure.message)
```

**Exceptions are thrown only below the repository. Above it, failures are values.** A
`FirebaseException` escaping `data/datasources/` is a bug.

`core/error/exceptions.dart`:

```dart
final class ServerException implements Exception {
  const ServerException(this.message);
  final String message;
}

final class CacheException implements Exception {
  const CacheException(this.message);
  final String message;
}
```
