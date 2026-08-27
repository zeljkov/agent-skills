# check-criteria — what earns a check

## A feature is finished when all of these hold

1. **Every artifact its plan names exists, in the layer the plan puts it in.** Walk the plan's §4/§5/§6 and find each one: entities, value objects, invariants, domain errors; the use case artifact and its handler; the ports it calls; request/response DTOs, the delivery endpoint, the outbound implementations. Missing piece in any layer means unfinished.
2. **The slice is wired end to end.** The composition root registers the handler and the port implementations. An unwired slice compiles, passes its unit tests, and cannot be used by anyone.
3. **Three-point agreement.** Every outcome in the use case's result type (§5) is mapped to a transport response in the delivery adapter (§6) **and** covered by a test (§7). An unmapped or untested error outcome is the most common way a slice looks finished and isn't.
4. **Verification is green.** Build, full suite, architecture tests or import linter if the project has them. Run it yourself where you can.

If the project genuinely has no such layer — no composition root, no separate delivery adapter — check the criterion against whatever plays that role and say so in the report. Do not skip it silently, and do not fail a feature for lacking a layer its plan never named.

## Never register on red, and never register on unknown

- **Red** — failing build, suite, or architecture test: nothing gets ticked for that feature, however complete the artifacts look. Report as a blocker.
- **Unknown** — if the suite cannot be run here, do not fall back to "the files all exist". File existence is evidence of writing, not of working. Two paths out: rest the tick on a green verification result reported by the build that just ran (a clean-feature build result carries one) and say so in the report, or return it as a blocker. There is no third path.

## When the code silently differs from the plan

A deviation the plan **records** is fine — verify against the recorded version. A port with a different shape, an outcome missing from the result type, a rule that moved layers: do not tick, do not fix either side, report it as a contradiction naming the section and what the code does instead. Deciding between them belongs to clean-architecture or the orchestrator, never to the registrar.
