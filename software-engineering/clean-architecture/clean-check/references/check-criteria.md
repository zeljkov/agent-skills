# check-criteria — what earns a check

## A feature is finished when all of these hold

1. **Every artifact its plan names exists, in the layer the plan puts it in.** Walk §4/§5/§6: entities, value objects, invariants, domain errors; the use case and its handler; the ports it calls; DTOs, delivery endpoint, outbound implementations. Anything missing means unfinished.
2. **The Dependency Rule holds in the code.** Read the imports, not the plan: nothing in domain or application code names anything in an outer layer, and data crosses boundaries as DTOs or plain structures — no domain entity handed outward, no framework request or database row handed inward. A violation is not ticked and not fixed; report it as a contradiction.
3. **The slice is wired end to end.** The composition root registers the handler and port implementations. An unwired slice compiles fine and can't be used.
4. **Outcomes agree across sections.** Every outcome in the result type (§5) maps to a transport response in the delivery adapter (§6) — an unmapped error outcome is the most common way a slice looks finished and isn't. Where §7 names tests, each outcome needs one too; where §7 reads "None — tests not requested", the mapping alone settles it.
5. **Verification is green.** Whatever the project has: the build always, the test suite if there is one, architecture tests or an import linter if present. Run it yourself where you can.

**Tests are never a criterion on their own.** A plan that asked for no tests is ticked on the five criteria alone — never withhold a tick for missing tests, and never report their absence under "Verified not finished" or as a contradiction.

If the project lacks a layer — no composition root, no separate delivery adapter — check the criterion against whatever plays that role and say so in the report. Never skip it silently, and never fail a feature for lacking a layer its plan never named.

## Never register on red, never on unknown

- **Red** — failing build, suite, or architecture test: nothing gets ticked for that feature, however complete the artifacts look. Report as a blocker. No test suite is not red — that project's verification is the build.
- **Unknown** — if verification cannot be run here, do not fall back to "the files all exist": file existence proves writing, not working. Two paths only: rest the tick on a green result reported by the build that just ran (a clean-feature build result carries one) and say so in the report, or return a blocker.

## When the code silently differs from the plan

A deviation the plan **records** is fine — verify against the recorded version. A port with a different shape, a missing outcome, a rule that moved layers: don't tick, don't fix either side — report a contradiction naming the section and what the code does instead. Deciding between them belongs to clean-architecture or the orchestrator, never the registrar.