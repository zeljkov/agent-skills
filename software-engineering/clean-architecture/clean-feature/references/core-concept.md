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
├── infrastructure/      # Interface Adapters layer
│   ├── repositories/
│   ├── gateways/
│   └── adapters/
└── presentation/        # Frameworks & Drivers layer (delivery side)
    ├── api/
    ├── cli/
    └── web/
```

Folder names are conventions, not law — an existing codebase's (or an earlier plan's) dialect wins over this layout. What is law is which layer each folder's contents belong to, and the Dependency Rule between those layers.

## Dependency inversion at a boundary — the pattern

The inner layer declares the interface (port); the outer layer implements it (adapter); the composition root injects the implementation. Placeholder names — substitute the project's own:

```python
# Use Cases layer — depends only on a port it owns
class UseCase:
    def __init__(self, repository: RepositoryPort):
        self._repository = repository

# Interface Adapters layer — implements the port
class PostgresRepository(RepositoryPort):
    ...
```

Control flows outward at runtime; the source-code dependency still points inward. This one pattern is how every boundary in the plan is crossed.

## The direction of dependencies

```
[Entities] <- [Use Cases] <- [Interface Adapters] <- [Frameworks & Drivers]
  (Domain)     (Application)                           (External)
```

Source-code dependencies point inward only. Data crossing a boundary is a DTO or plain structure — never a domain entity handed outward, never a framework or database object handed inward.
