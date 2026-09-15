# Clean Architecture in Dart & Flutter project

General Clean Architecture principles (the concentric circles, the Dependency Rule, etc) come from the `clean-architecture` skill. This guide holds everything technology-shaped — framework, folder layout, the contents, naming, package imports, error handling, and a vertical slice — and **extends the skill by specifying how each of those principles takes concrete form in Dart and Flutter project**.

One exception: the `flutter-apply-architecture-best-practices` skill does not apply here — it is Flutter's UI/Logic/Data layering with MVVM view models, a different decomposition end to end.

Read it before planning or writing any feature code.

## Clean Architecture backbone

The Clean Architecture circles collapse into three layer directories (per feature). The fourth ring — frameworks and drivers — is the third-party dependencies pinned in `pubspec.yaml` (Firebase SDK, the Flutter widget library, GetIt, etc) and the glue that configures them, which can be swapped without any inner layer changing.

**Essential concept one-liner:**
`domain/` imports only `core/` innermost ring (`failures.dart`, `result.dart`, `use_case.dart`) ·
`data/` imports `domain/` + `core/` · `presentation/` imports `domain/` + `core/` but **never**
`data/` · across features, only `presentation/` → another feature's `domain/` · only the composition
root imports every layer — `router/` among it, reaching feature `presentation/pages/` only.

### Clean Architecture structure summary

| Clean Arch | Directory | Definitions & Constraints |
| --- | --- | --- |
| **Entities** (innermost) | `core/` | *Not* entities: the type contract every domain layer is written in. Zero business meaning. |
| **Entities** (innermost) | `features/<f>/domain/entities/` | Plain Dart business nouns and their invariants, owned by exactly one feature. |
| **Use Cases** | `features/<f>/domain/use_cases/` | One class per user intent. Orchestrates entities and repository interfaces. |
| | `features/<f>/domain/repositories/` | Abstract contracts only — what the use case is written against instead of any concrete source. Declaring them inside the domain *is* the dependency inversion. |
| **Interface Adapters** (driven / machine) | `features/<f>/data/repositories/` | Implements the contract. Picks remote vs local; the only place an exception becomes a `Failure`. |
| | `features/<f>/data/models/` | DTOs shaped by the wire or the table. The model type is never named outside `data/`. |
| | `features/<f>/data/data_sources/` | Gateway: dumb wrapper around one mechanism — raw `package:http` or Firebase SDK calls. Throws raw exceptions. Its signatures name models only, never an entity type. |
| | `core/infrastructure/` | Shared gateway: one of each **cross-feature** mechanism, behind an interface — `api_client.dart`. A single-feature SDK stays in that feature's data source. |
| **Interface Adapters** (driving / human) | `features/<f>/presentation/bloc/<f>/` | Intent → use case calls; entities → view state. Calls use cases **only**. |
| | `features/<f>/presentation/bloc_container/` | The only widget that resolves `serviceLocator` and provides blocs. Wraps a `child`, holds no layout. |
| | `features/<f>/presentation/pages/` | View: renders sealed state. Never imports `data/`. |
| | `features/<f>/presentation/widgets/` | Feature-scoped views. Never imports `data/`. |
| | `core/common/pages/` | Shared views with no feature of their own — `NotFoundPage`. |
| | `core/common/widgets/` | Generic views — `AppButton`, `AppInput`. No domain import, no bloc. |
| **Frameworks & Drivers** (outermost) | `pubspec.yaml` dependencies | `http`, Firebase, Flutter, get_it. Reached only through an adapter. |
| | `core/config/theme/` | Material 3 theme and the design tokens. Framework configuration, not an adapter. Never read by `domain/` or `data/`. |
| | `core/config/flutter_gen/` | `flutter_gen` output — typed asset and font references. Generated, never hand-edited; read on the outermost ring only (`router/`, `pages/`, `widgets/`). |
| | `core/config/firebase_options.dart` | `flutterfire configure --out=…` output — `DefaultFirebaseOptions`. Generated, never hand-edited; read by `main_*.dart` only, before DI exists. |
| | `core/constants/` | `api_urls.dart`, `firestore_collections.dart`, `environment.dart`. Read **only** by the composition root, which injects the values inward. |
| **Main** (composition root) | `main_*.dart` | ~20-line entrypoint per environment. Builds the `Environment`, initialises Firebase, calls `bootstrap()`. |
| | `bootstrap.dart` | Shared startup: registers dependencies, runs `MyApp`. |
| | `service_locator.dart` | The get_it instance, at the root of `lib/` beside `bootstrap.dart`. Calls one `register*Module()` per feature. |
| | `router/` | `app_routes.dart` (the path constants) and `app_router_provider.dart` (`AppRouterProvider`, which owns the `GoRouter`), in their own folder under `lib/` — the same binding job as `service_locator.dart`, for pages. Imports feature `presentation/pages/` and nothing deeper — never `domain/` or `data/`. |
| | `features/<name>/<name>_module.dart` | That feature's registrations, deleted with the feature. Part of the composition root, which is the only code allowed to import every layer. |
| **Cross-cutting** | `test/` | Mirrors `lib/` one for one. |
| | `analysis_options.yaml` + import lint | Enforces the arrows mechanically. |

`core/` is not a ring — read the row, not the directory name: `core/error/failures.dart`,
`core/utils/result.dart` and `core/use_cases/use_case.dart` are innermost; `core/error/exceptions.dart`
and `core/infrastructure/` are outermost.

**The domain layer is pure Dart.** `domain/` may import the Dart SDK, `package:equatable` and those
three innermost `core/` files — nothing else.

---

### The Dependency Rule, as import constraints

```
presentation/  ──imports──▶  domain/          ✅
data/          ──imports──▶  domain/          ✅
presentation/  ──imports──▶  core/            ✅  (not infrastructure/, constants/, exceptions.dart)
data/          ──imports──▶  core/            ✅  (not constants/, config/, common/)
domain/        ──imports──▶  core/            ✅  (failures.dart, result.dart, use_case.dart only)
domain/        ──imports──▶  equatable        ✅  (value equality only)
domain/        ──imports──▶  other packages   ❌
presentation/  ──imports──▶  data/            ❌  (see below)
data/          ──imports──▶  presentation/    ❌
```

`main_*.dart`, `bootstrap.dart`, `service_locator.dart`, `router/` and the per-feature
`*_module.dart` files import every layer — they are the composition root, the outermost ring.
`router/` imports feature `presentation/pages/`; nothing under `core/` imports a feature.
`serviceLocator` is read in `presentation/bloc_container/` and nowhere else.

Two placement invariants follow from this. **Every file directly in `lib/` is hand-written composition
root** — `main_*.dart`, `bootstrap.dart`, `service_locator.dart`, nothing else; the route table is composition
root too, filed in `lib/router/` like the feature modules are filed in their features. **Every generated file
lives in a named folder** — `core/config/firebase_options.dart`, `core/config/flutter_gen/`,
`lib/l10n/`, and `*.freezed.dart` beside the bloc that owns it. A generator's default output path is
not a placement decision; `tool/check_architecture.dart` rejects the one default that would break the
first invariant (`stray-generated`).

---

## Clean Architecture directory structure

Feature-first: features are top-level, layers nest inside them.

```
lib/
├── main_dev.dart                      # environment entrypoint → bootstrap()
├── main_prod.dart
├── bootstrap.dart                     # shared startup: DI + runApp
├── service_locator.dart               # the get_it instance + setup entrypoint
├── router/
│   ├── app_routes.dart                # route paths
│   └── app_router_provider.dart       # AppRouterProvider — owns the GoRouter
├── core/                              # Shared across all features
│   ├── common/
│   │   ├── pages/                     # NotFoundPage, etc.
│   │   └── widgets/                   # AppButton, AppInput
│   ├── config/
│   │   ├── firebase_options.dart      # generated by `flutterfire configure --out=…` — never hand-edited
│   │   ├── flutter_gen/assets.gen.dart # generated asset & font references — never hand-edited
│   │   ├── theme/app_theme.dart       # Light & dark Material 3 theme + design tokens
│   │   └── translations/              # generated locale keys (catalogues in assets/translations/)
│   ├── constants/
│   │   ├── api_urls.dart
│   │   ├── firestore_collections.dart # collection names — injected, never imported by data/
│   │   └── environment.dart           # Environment.dev / .prod, base URLs, feature flags
│   ├── error/
│   │   ├── failures.dart              # Domain-layer failures (Result) — innermost ring
│   │   └── exceptions.dart            # Data-layer exceptions — outermost ring, data/ only
│   ├── infrastructure/                # http, Firebase & co — one file per mechanism
│   │   ├── api_client.dart
│   │   ├── network_info.dart
│   │   └── secure_storage.dart
│   ├── use_cases/
│   │   └── use_case.dart               # Base UseCase<T, P> + StreamUseCase<T, P>
│   └── utils/
│       └── result.dart                # sealed Result<T> — Ok | Err
│
└── features/
    └── auth/                          # One folder per feature
        ├── auth_module.dart           # this feature's get_it registrations
        ├── data/                      ← DATA LAYER
        │   ├── data_sources/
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
        │   └── use_cases/
        │       └── login_use_case.dart # One file per use case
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
| **domain** | `core/` — `failures.dart`, `result.dart`, `use_case.dart` only; `package:equatable` | data, presentation, Flutter SDK, any other pub package |
| **data** | domain; `core/` — not `constants/`, `config/`, `common/` | presentation |
| **presentation** | domain (via BLoC); `core/` — not `infrastructure/`, `constants/`, `exceptions.dart` | data directly |

- **Entities** → plain Dart objects, no serialization methods
- **Models** → extend their entity and **must** own serialization: `fromMap` / `toMap` on this
  stack, `fromJson` / `toJson` when the wire is JSON. The entity never carries either.
- **Use cases** → one per business action, return `Result<T>`
- **Repository contract** → lives in domain, implemented in data
- **BLoC/Cubit** → **must** call use cases only. A repository, data source or service in a BLoC
  constructor is a Dependency Rule violation, not a shortcut — wrap it in a use case, streams included

---

### Adding a New Feature

Build inside-out — the order below is the order to write the files in. Starting at `data/` shapes the
entity around the wire.

```
lib/features/orders/
├── domain/                                       # 1. innermost, pure Dart
│   ├── entities/order.dart
│   ├── repositories/order_repository.dart
│   └── use_cases/get_orders_use_case.dart
├── data/                                         # 2. fulfils the domain contract
│   ├── data_sources/order_remote_data_source.dart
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

**An environment is not a flavor.** `Environment` is a runtime value the entrypoint picks and passes
inward — `flutter run -t lib/main_dev.dart` is the whole mechanism. Add a flavor only when the
*build* must differ: a distinct bundle id or app name, or a per-environment `google-services.json`
and `GoogleService-Info.plist`. Then compose the two — `flutter run --flavor dev -t lib/main_dev.dart`.

---

## Implementation vertical slice

The `orders` feature, traced end to end as skeletons — every file at its real path, with the
members that carry the layering. This is the reference shape; new features copy it.

### `features/orders/domain/entities/order.dart`

Pure Dart; `equatable` supplies value equality.

```dart
import 'package:equatable/equatable.dart';

enum OrderStatus { placed, paid, shipped, delivered, cancelled }

class Order extends Equatable {   // not `final`: OrderModel extends it
  final String id, reference;
  final OrderStatus status;
  final DateTime placedAt;
  final List<OrderLine> lines;
  final String? trackingNumber;

  Money get total;         // enterprise business rule: the total is derived, never stored
  bool get isCancellable;  // placed or paid, and not yet shipped

  @override
  List<Object?> get props => [id, reference, status, placedAt, lines, trackingNumber];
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

### `core/use_cases/use_case.dart`

```dart
import 'package:equatable/equatable.dart';

abstract interface class UseCase<T, Params> {
  Future<Result<T>> call(Params params);
}

/// The same contract for a continuous read. A repository stream is never handed to a
/// BLoC directly — it reaches one through a `StreamUseCase`.
abstract interface class StreamUseCase<T, Params> {
  Stream<Result<T>> call(Params params);
}

/// For use cases that take no arguments: `await signOut(NoParams())`.
final class NoParams extends Equatable {
  const NoParams();

  @override
  List<Object?> get props => const [];
}
```

### `features/orders/domain/use_cases/place_order_use_case.dart`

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

### `features/orders/domain/use_cases/watch_orders_use_case.dart`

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

### `features/orders/domain/use_cases/cancel_order_use_case.dart`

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

### `features/orders/data/data_sources/order_remote_data_source.dart`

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

Imports `domain/use_cases/` only. It never names `OrderRepository`, let alone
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

Layout and rendering only — no business logic, no `serviceLocator`. `AppRouterProvider` builds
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
`core/`, always use `package:<app-name>/...` — for the crossings the Dependency Rule allows. Never reach into another feature with `../../`.
