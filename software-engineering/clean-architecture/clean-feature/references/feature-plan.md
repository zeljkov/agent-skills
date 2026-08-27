# Feature Plan — Vertical Slice

Input: a single feature / use case requirement. Output: one markdown document tracing that feature **through every layer** — a vertical slice — so a developer can implement it end to end while respecting the Dependency Rule.

Plan the slice inside-out (Domain → Application → Adapters → Frameworks), because each outer part depends on interfaces the inner part declares.

## Document template

```markdown
# Feature Plan: <feature name>

## 1. Feature summary
The feature in a paragraph: actor, trigger, outcome. Command or query?
Acceptance criteria as given or as inferred (mark inferred ones).
Open questions / assumptions.

## 2. Context
Existing codebase conventions this slice conforms to (folder layout, naming,
error style, how existing slices look) — or greenfield notes. If the slice
needs an entity, port, or feature area that doesn't exist yet, say so here
and list it as a prerequisite step in §8.

## 3. Slice map
One diagram (Mermaid or ASCII) of this feature's path through the layers:
delivery adapter → use case → entities → ports → outbound adapters.
Every arrow must respect the Dependency Rule; ports sit on the boundary lines.

## 4. Domain layer
- Entities/value objects this feature touches; NEW invariants, methods,
  domain events, or domain errors it adds to them (with error codes).
- If nothing changes in the domain, state that explicitly — many queries don't.

## 5. Application layer
- The use case artifact: `<Verb><Entity>Command` / `Get<X>Query`, its input
  fields, and its result type (success payload + possible error outcomes).
- The handler's orchestration, step by step (load → check → mutate → persist →
  raise/notify), naming which port each step calls.
- Input validation rules (shape validation here; business invariants stay on the entity).
- Ports this feature needs: reused existing ones vs. NEW ones (define new ones fully:
  name + methods).

## 6. Interface adapters
- Delivery side: endpoint/controller/handler — route or entry point, request DTO,
  response DTO, mapping of each error outcome to a transport response
  (e.g. NotFound→404). No business logic.
- Outbound side: implementation notes for each NEW port (which table/API/queue,
  mapping to/from domain types).

## 7. Tests
Only if the user asked for tests. If they did not, this section reads exactly
"None — tests not requested" and nothing else: not a gap, not a follow-up.
When they did, concrete test cases by name, per layer:
- Domain: invariant tests (e.g. `cancel_rejects_within_24h_of_start`).
- Application: handler tests with doubles — one per outcome in §5's result type.
- Adapters: integration test(s) for new outbound adapters; endpoint mapping test.
- One end-to-end happy path if the project has that harness.

## 8. Implementation order
Numbered steps, inside-out, each independently verifiable — prerequisites from §2
first, then Domain, Application, adapters, wiring. If §7 names tests, they ride
alongside the step they cover (or lead it, if the project works test-first).
Finish with the project's verification command(s) — build always; the test suite
only if §7 named tests; architecture tests only if the plan introduces them.
```

## Guidance

- **One slice, one use case.** If the "feature" decomposes into several use cases ("manage bookings"), stop and switch to the general plan — or ask the user to pick one slice.
- **Classify first**: command (state change — has invariants, events, validation) or query (read — usually no domain change, projects straight to a response DTO, must not return entities).
- **Reuse before invention.** In an existing codebase the slice should look like its neighboring slices: same naming pattern, same folders, same error style. Copy the project's dialect, and say in §2 which existing slice you used as the reference example.
- **Every error outcome named in §5 must appear again in §6**, mapped to a transport response — an outcome the delivery adapter cannot express is the most common gap in slice plans. Where §7 names tests, each outcome appears a third time, as a test.
- **New ports need justification.** A new port is warranted by a genuine boundary (external system, swap-ability, keeping the use case constructible without infrastructure) — not by symmetry with other slices. If an existing port already offers the needed method, extend or reuse it.
- **Tests are opt-in** (see principles.md). Plan them only when the user asked; otherwise §7 says so in one line and no section treats their absence as unfinished work.
