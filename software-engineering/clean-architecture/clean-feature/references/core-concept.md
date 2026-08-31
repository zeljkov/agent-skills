# Core Concept — Project Shape

Quick orientation for the shape a Clean Architecture project takes on disk and at its boundaries. The rules themselves live in [principles.md](principles.md); this file only shows the canonical structure they produce. Terminology follows principles.md: the four layers are **Entities (Domain)**, **Use Cases (Application)**, **Interface Adapters**, and **Frameworks & Drivers**.

## Canonical directory structure

```
src/
├── domain/              # Entities layer
│   ├── entities/
│   ├── value_objects/
│   └── domain_services/
├── application/         # Use Cases layer
│   ├── use_cases/
│   ├── ports/           # Interfaces the use cases own
│   └── dtos/            # Input/output models crossing boundaries
├── infrastructure/      # Interface Adapters — driven side
│   ├── repositories/
│   ├── gateways/
│   └── adapters/
├── presentation/        # Interface Adapters — driving side
│   ├── api/
│   ├── cli/
│   └── web/
└── main/                # Frameworks & Drivers: composition root, DI wiring
```

`infrastructure/` and `presentation/` are the two sides of one ring: presentation drives inward (intent → use case, entities → view state), infrastructure is driven outward (ports → DB, HTTP, SDKs). The Frameworks & Drivers layer is mostly *not* your code — the web framework, the database, the UI toolkit, the third-party SDKs — so the only folder it owns is the composition root that wires them to the ports.

Folder names are conventions, not law — an existing codebase's (or an earlier plan's) dialect wins over this layout. What is law is which layer each folder's contents belong to, and the Dependency Rule between those layers.

## Dependency inversion at a boundary — the pattern

The inner layer declares the interface (port); the outer layer implements it (adapter); the composition root injects the implementation.

Control flows outward at runtime; the source-code dependency still points inward. This one pattern is how every boundary in the plan is crossed.

## The direction of dependencies

```
[Entities] <- [Use Cases] <- [Interface Adapters] <- [Frameworks & Drivers]
  (Domain)     (Application)                           (External)
```

Source-code dependencies point inward only. Data crossing a boundary is a DTO or plain structure — never a domain entity handed outward, never a framework or database object handed inward.
