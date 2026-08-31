# Clean Architecture Tests for Dart & Flutter project

The Dependency Rule dictates the test strategy — real inward, doubled outward — so this structure
defines where tests live, the harness and doubles each layer takes, and the constraints that
never bend.

Read it before writing or reviewing tests.

## Test folder structure

`test/` mirrors `lib/` one for one. Fixtures are the only addition, and each file sits beside the
layer it belongs to so a domain test can never reach a DTO.

```
test/
├── core/
│   ├── utils/result_test.dart
│   ├── error/failures_test.dart
│   └── usecases/usecase_test.dart
├── features/
│   └── orders/
│       ├── domain/
│       │   ├── entities/order_test.dart
│       │   ├── usecases/
│       │   │   ├── place_order_usecase_test.dart
│       │   │   ├── cancel_order_usecase_test.dart
│       │   │   └── watch_orders_usecase_test.dart
│       │   └── order_fixtures.dart          # canonical Order entities — no DTO, no map
│       ├── data/
│       │   ├── models/order_model_test.dart
│       │   ├── datasources/order_remote_data_source_test.dart
│       │   ├── repositories/order_repository_impl_test.dart
│       │   └── order_model_fixtures.dart    # OrderModel instances + the normalised
│       │                                    # Map<String, dynamic> the DTO is built from
│       └── presentation/
│           ├── bloc/orders/order_list_bloc_test.dart
│           ├── bloc_container/orders_bloc_container_test.dart
│           └── pages/order_list_page_test.dart
```

A fixture file carries the layer's own vocabulary and nothing outward of it: entity fixtures hold
`Order`, DTO fixtures hold `OrderModel` and plain maps. Firestore-shaped input — snapshots,
`Timestamp` values — is built inline in the data source test, the one file allowed to name those
types.

## Test structure plan

| Layer | Test with | Mock/fake |
| --- | --- | --- |
| Entity | plain `test()` | nothing — pure Dart, no mocks needed |
| Use case | plain `test()` | `mocktail` mock of the repository **interface** |
| Stream use case | plain `test()` + `expectLater`/`emitsInOrder` | `mocktail` mock of the repository interface returning a controlled `Stream<Result<T>>` |
| DTO | plain `test()` | normalised fixture maps; no Firebase types, no Firebase mocks |
| Data source | plain `test()` | `mocktail` mock of the Firebase/HTTP client it wraps; assert SDK exceptions are rethrown as `ServerException` and that `Timestamp` is converted before `fromMap` |
| Repository impl | plain `test()` | `mocktail` mock of the data source **interface**; assert exceptions become `Result.err` |
| BLoC | `bloc_test` | `mocktail` mocks of the use cases only; assert the emitted state sequence, and that a stream subscription is cancelled in `close()` |
| BLoC container | `testWidgets` | register fakes in a fresh `GetIt` in `setUp`, `reset()` in `tearDown`; assert the bloc reaches the child |
| Page/widget | `testWidgets` | `bloc_test`'s `MockBloc`, or a real bloc over mocked use cases; never `serviceLocator` |

## Testing constraints

- **A domain test that needs a mock of anything outside `domain/` means the domain isn't pure.** Treat
  it as a design smell, not a test problem.
- **Always mock the interface, never the `Impl`.** Mocking `OrderRepositoryImpl` in a use-case test
  couples the domain test to the data layer and defeats the inversion. Blocs are the one exemption —
  they have no interface, so a page test doubles the concrete class with `MockBloc`.
- **A bloc test never mocks a repository or a data source.** A bloc calls use cases only; a repository
  in its constructor is a Dependency Rule violation, and the test that mocks one hides it.
- **Test files follow the source filename plus `_test`.** `get_orders_usecase.dart` →
  `get_orders_usecase_test.dart`, and the bloc keeps its feature segment: `bloc/<f>/`.
