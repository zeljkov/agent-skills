# Clean Architecture Ground Rules

The rules every plan must respect. Sources: Robert C. Martin, "The Clean Architecture" (2012), and standard elaborations of it. When the plan and these rules conflict, the plan is wrong.

## The four layers

Concentric circles; inner = policy, outer = mechanism. The layer *count* is not sacred — four is the canonical presentation, and a project may merge or split circles — but the Dependency Rule between whatever circles exist is non-negotiable.

| Layer | Contains | Answers |
|---|---|---|
| **Entities** (Domain) | Enterprise-wide business rules: entities, value objects, domain events, domain errors, domain services. Pure — no framework, no I/O, no annotations from outer layers. | "What is always true about the business, regardless of this application?" |
| **Use Cases** (Application) | Application-specific business rules: use case interactors (commands/queries), ports (interfaces the use cases own), application DTOs, validation of input shape. Orchestrates entities; does not know *how* anything outside is done. | "What can a user of this application do, step by step?" |
| **Interface Adapters** | Translators: controllers/endpoints, presenters, gateways, repository implementations, mappers. Convert between the format most convenient for use cases/entities and the format most convenient for the outside (DB rows, JSON, view models). | "How does data change shape at the border?" |
| **Frameworks & Drivers** | The web framework, the database, the UI toolkit, message brokers, third-party SDKs, composition root / DI wiring. Kept at arm's length; mostly glue. | "Which tools did we happen to pick today?" |

## The Dependency Rule

**Source-code dependencies point only inward.** Nothing in an inner circle may name anything in an outer circle — no class, function, variable, or data format. Concretely:

- Entities import nothing from Application, Adapters, or Frameworks.
- Use cases import Domain (and their own layer) only.
- Adapters import Application and Domain; Frameworks import anything.
- Changes in outer circles (swap the DB, swap the web framework) must not force changes in inner circles.

## Crossing boundaries

When control must flow outward (a use case needs the database, or must present a result) but dependencies may not:

- The **inner layer defines the interface** (a *port*): `BookingRepository`, `PaymentGateway`, `NotificationSender`, an output port for a presenter.
- The **outer layer implements it** (an *adapter*), and the composition root injects the implementation. This is the Dependency Inversion Principle doing the load-bearing work — control flows outward, source dependency still points inward.
- **Data crossing a boundary is a simple structure** — a DTO, a plain record, argument lists. Never pass domain entities out to the delivery mechanism, never pass database rows or framework request objects in to a use case.

## Where logic lives

- **Entities decide, use cases orchestrate, adapters translate, frameworks deliver.** A business invariant ("a booking cannot be cancelled less than 24h before start") belongs on the entity; the sequence ("load booking → cancel → refund → notify") belongs in the use case; HTTP status mapping belongs in the adapter.
- Expected business failures are values (result/error objects with stable codes), not exceptions used for control flow — this keeps use cases honest about their outcomes and endpoints trivially able to map them.

## SOLID, as it applies here

- **SRP** draws the layer and slice boundaries: one reason to change per module.
- **OCP/LSP** let adapters be swapped behind ports without touching inner code.
- **ISP** keeps ports small and per-consumer — a use case should depend on the two methods it calls, not a 30-method repository.
- **DIP** is the boundary-crossing mechanism itself (above).

## Testing — testability is mandatory, tests are not

Clean Architecture requires that business rules **can** be tested without the UI, the database, or any other external element. It does not require that anyone write those tests. Martin's claim is about a property of the structure — "a system that is intrinsically testable" — not about a test suite. Keep the distinction: the Dependency Rule is non-negotiable, a test suite is a choice.

**Therefore tests are opt-in throughout this skill pack.** The default for a plan or a slice is **no tests**, and that default is not a compromise to apologize for — an untested slice that obeys the Dependency Rule is a correct Clean Architecture slice.

- **Only the user turns tests on.** Plan and write tests when the user asks for them — at invocation, in the requirement, or in answer to a question. Never infer the request from the feature's importance, from a risk you perceive, or from the presence of a test framework in the repository.
- **An existing suite is a reason to raise it, not to assume it.** If the codebase already tests slices like this one, say so and ask whether this slice should follow suit; in orchestrated runs, carry the run's setting and record the observation rather than acting on it.
- **Testability still binds even with no tests.** Ports stay injectable, entities stay free of I/O, handlers stay constructible with doubles. A design that could not be tested is a defect whether or not tests exist.
- **Never treat a missing test as unfinished work.** Do not list absent tests as gaps, deferred items, risks, or follow-ups when tests were not requested.

When the user **does** ask for tests, this is the per-layer shape to plan for:

- Domain: plain unit tests, zero mocks, zero infrastructure.
- Application: unit tests with test doubles for ports.
- Adapters: narrow integration tests (repository against a real or containerized DB; endpoint mapping tests).
- End-to-end: a thin layer of tests through the delivery mechanism for the critical paths.

Architecture tests and import linters are a separate question from testing. They enforce the Dependency Rule mechanically rather than verifying behavior, so a plan may propose one on its own merits even in a run with no tests — but it is a proposal for the user, not a requirement, and the same opt-in rule applies.

## Anti-over-engineering caveat

Clean Architecture is a means to independence and testability, not a ceremony. A plan should *not* introduce a port, mapper, or layer whose only effect is indirection: if there is exactly one conceivable implementation and no boundary to protect, leave it out and say why. Prefer the smallest structure that keeps the Dependency Rule intact.
