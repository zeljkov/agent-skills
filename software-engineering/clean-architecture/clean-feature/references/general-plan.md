# General Plan — Entire or Partial Requirement

Input: a requirement covering multiple capabilities (a product, an epic, a module). Output: one markdown document that explains how to implement it under Clean Architecture, **layer by layer and phase by phase**. A reader should be able to start building from it without re-deriving the architecture.

Work inside-out: fill in Domain first, then Application, then the outer layers — each outer section may only reference interfaces already declared by the sections above it.

## Document template

Use this structure. Keep every section; write "None" rather than deleting a heading, so gaps are visible.

```markdown
# Implementation Plan: <requirement name>

## 1. Requirement summary
What we are building, in a paragraph. Actors. In scope / out of scope.
Open questions for the stakeholder (anything you had to assume — list the assumption too).

## 2. Context
Greenfield or existing codebase. If existing: the conventions discovered
(layer folder names, error-handling style, how boundaries are crossed today)
that this plan conforms to. Target stack, if known — named only here and in layer 4.

## 3. Domain layer (Entities)
For each entity / value object / aggregate:
- Name, one-line purpose
- Key attributes and **invariants** (the business rules it enforces itself)
- Domain events it raises, domain errors it can produce
Relationships between entities. What is deliberately NOT in the domain (e.g. persistence concerns).

## 4. Application layer (Use Cases)
The use-case inventory — the heart of the plan. A table works well:

| Use case | Command/Query | Entities touched | Ports needed | Notes |
|---|---|---|---|---|

Then, for each **port** (interface owned by this layer): name, the methods the use
cases actually call, and which use cases consume it. Application-level DTOs.

## 5. Interface adapters
Per port: the planned adapter implementation (e.g. `SqlBookingRepository`,
`StripePaymentGateway`) — one line each.
Delivery-side adapters: controllers/endpoints/handlers grouped by feature,
request/response DTOs, mapping responsibilities. No business logic here — say so.

## 6. Frameworks & drivers
Concrete choices (web framework, DB, broker, DI container) and what stays replaceable.
Composition root: where wiring happens.

## 7. Dependency map
A small diagram (Mermaid or ASCII) showing the layers and arrows — all pointing inward —
plus the ports on the boundaries. This is the picture the team checks PRs against.

## 8. Implementation phases
Ordered, part by part; each phase leaves the system testable:
- Phase 1: Domain — entities + invariants + unit tests (no infrastructure).
- Phase 2: Application — a first thin set of use cases + ports + tests with doubles.
- Phase 3: Adapters + composition root — one real path end to end (walking skeleton).
- Phase 4+: remaining use cases in vertical slices, in priority order. List the slices
  by name — each is a candidate for a follow-up feature plan (specific starting point).
Call out which phases can proceed in parallel.

## 9. Testing strategy
What is tested at each layer and how (per principles.md). Whether an architecture
test / import linter will enforce the Dependency Rule, and where it lives.

## 10. Risks and deliberate simplifications
Where the plan chose less abstraction on purpose (and why that's safe), known risks,
and what would trigger revisiting a decision.
```

## Guidance

- **Derive use cases from the requirement's verbs**, entities from its nouns — then sanity-check: every use case must be nameable as verb+noun and classifiable as a command (state change) or query (read).
- **Partial requirements** are normal. Plan only what the requirement covers, but note in §1 the neighboring capabilities that will exist someday, so boundaries are drawn where they'll need to be.
- **Right-size the plan to the requirement.** A three-use-case module doesn't need ten ports. Apply the anti-over-engineering caveat from principles.md and record the simplifications in §10.
- **Phases are the "part by part" promise.** Each phase must end in something runnable or at least fully testable; "big bang at the end" phasing defeats the purpose.
