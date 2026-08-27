# check-criteria — what earns a check

## A feature is finished when all of these hold

1. **Every artifact its plan names exists, in the layer the plan puts it in.** Walk the plan's §4/§5/§6 and find each one: entities, value objects, invariants, domain errors; the use case artifact and its handler; the ports it calls; request/response DTOs, the delivery endpoint, the outbound implementations. Missing piece in any layer means unfinished.
2. **The slice is wired end to end.** The composition root registers the handler and the port implementations. An unwired slice compiles perfectly well and cannot be used by anyone.
3. **Outcomes agree across sections.** Every outcome in the use case's result type (§5) is mapped to a transport response in the delivery adapter (§6) — an unmapped error outcome is the most common way a slice looks finished and isn't. Where §7 names tests, each outcome must be covered by one as well; where §7 reads "None — tests not requested", the mapping alone settles it and a missing test is not a finding.
4. **Verification is green.** Whatever verification the project actually has: the build always, the test suite if there is one, architecture tests or an import linter if the project has them. Run it yourself where you can.

**Tests are never a criterion on their own.** Clean Architecture requires testability, not tests. A feature whose plan asked for no tests is ticked on the four criteria above with no test evidence at all — do not withhold a tick for missing tests, and do not report their absence under "Verified not finished" or as a contradiction.

If the project genuinely has no such layer — no composition root, no separate delivery adapter — check the criterion against whatever plays that role and say so in the report. Do not skip it silently, and do not fail a feature for lacking a layer its plan never named.

## Never register on red, and never register on unknown

- **Red** — failing build, suite, or architecture test: nothing gets ticked for that feature, however complete the artifacts look. Report as a blocker. A project that has no test suite is not red; it is a project whose verification is the build.
- **Unknown** — if the project's verification cannot be run here, do not fall back to "the files all exist". File existence is evidence of writing, not of working. Two paths out: rest the tick on a green verification result reported by the build that just ran (a clean-feature build result carries one) and say so in the report, or return it as a blocker. There is no third path.

## When the code silently differs from the plan

A deviation the plan **records** is fine — verify against the recorded version. A port with a different shape, an outcome missing from the result type, a rule that moved layers: do not tick, do not fix either side, report it as a contradiction naming the section and what the code does instead. Deciding between them belongs to clean-architecture or the orchestrator, never to the registrar.
