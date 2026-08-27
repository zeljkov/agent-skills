# The done bar — what earns a tick

A tick is a claim that the work exists and works. It is read as fact by everything downstream and is almost never re-checked, so the bar is evidence in the codebase, not a plausible story about it.

## A feature is finished when all of these hold

1. **Every artifact its plan names exists, in the layer the plan puts it in.** Walk the plan's §4/§5/§6 and find each one in the code: entities, value objects, invariants, domain errors; the use case artifact and its handler; the ports it calls; request/response DTOs, the delivery endpoint, and the outbound implementations of those ports. A missing piece in any layer means the slice is not finished, however complete the rest looks.
2. **The slice is wired end to end.** The composition root registers the handler and the port implementations. An unwired slice compiles, passes its unit tests, and cannot be used by anyone — that is not done.
3. **Three-point agreement.** Every outcome in the use case's result type (§5) is mapped to a transport response in the delivery adapter (§6) **and** covered by a test (§7). An unmapped or untested error outcome is the most common way a slice looks finished and isn't.
4. **Verification is green.** The project's build, its full test suite, and its architecture tests or import linter if it has them. Run it yourself where you can.

## Never register on red, and never register on unknown

- **Red** — a failing build, a failing suite, or a failing architecture test means nothing gets ticked for that feature, no matter how complete the artifacts look. Report it as a blocker.
- **Unknown** — if the suite genuinely cannot be run here (no runtime, missing dependencies, no network), do not fall back to "the files all exist, so it's done". File existence is evidence of writing, not of working. Two paths out: use a green verification result reported by the build that just ran (a clean-feature build result carries one) and say in the report that the tick rests on it, or return the situation as a blocker. Never invent the third path.

## Partial work

A feature-level box is binary. Leave it unticked and name precisely what is missing — "endpoint and mapping exist, no integration test for the payment gateway adapter" is useful to whoever picks it up; "partially done" is not.

Step-level items inside a feature implementation plan are the exception, and the reason the plan has them: tick each §8 step whose artifact exists and whose named tests pass, even while the feature as a whole stays unticked. A plan showing four of seven steps ticked is an accurate picture of a half-built slice.

## When the code and the plan disagree

- The plan **records** the deviation (clean-feature notes mechanical gaps in the plan as it builds) — fine, that is the plan and the code agreeing about a difference. Verify against the recorded version.
- The code **silently** differs — a port with a different shape, an outcome that isn't in the result type, a rule that moved layers. Do not tick, and do not fix either side. Report it as a contradiction: which section, what the code does instead. Deciding between them belongs to clean-architecture or the orchestrator, never to the registrar.

## When a checked box no longer holds

If the code does not support something already ticked, leave the tick alone and report it. Unchecking looks like bookkeeping but it is a claim that work was lost or reverted — a claim this skill has no way to verify and no mandate to make.
