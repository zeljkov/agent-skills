# Clean Architecture Agent Skills Pack

A skill pack that carries a requirement all the way to working code under Clean Architecture — the four layers, the Dependency Rule, etc — with a written plan behind every slice.

The pack is built on a strict separation of roles: one skill conducts, one plans, one builds, one verifies. Each skill does exactly one job and hands a structured result to the next, so a whole requirement, a single feature plan, or one vertical slice can each enter the pipeline at the right door.

## Clean Architecture Agent package

| Skill | Role | Invoke | Function |
|---|---|---|---|
| **clean-start** | Orchestrator | `/clean-start <features breakdown and development plan>` | Traverses a processed requirement feature by feature, in priority order, through Align → Plan → Build → Register — and ties everything together with a master implementation document. |
| **clean-architecture** | Planner | `/clean-architecture <requirement or feature>` | Produces the plan document: a general layer-by-layer, phased plan for a whole requirement, or a single feature traced as a vertical slice through every layer. Plans only — writes no production code. |
| **clean-feature** | Executor | `/clean-feature <feature implementation plan>` | Executes a plan as written: builds the vertical slice inside-out (Domain → Application → Adapters → Wiring) with the Dependency Rule enforced at write time, and tests only where the plan names them. |
| **clean-check** | Verifier | `/clean-check <documents and the feature just built>` | Verifies a finished feature against its plan and the codebase — artifacts in the layers the plan puts them in, the slice wired end to end, every result-type outcome mapped, verification green — then registers it by ticking the boxes in every document that carries one. |

## The pipeline, stage by stage

```
requirement (features breakdown + development plan)
        │
        ▼
  clean-start ──── conducts the run, feature by feature, in priority order
        │
        ├─ Align ────► grilling subagent → interviews until the shape is agreed
        ├─ Plan ─────► clean-architecture → feature implementation plan (markdown)
        ├─ Build ────► clean-feature → working vertical slice, verification green
        ├─ Register ─► clean-check → verified against the code, mark in every document
        │
        ▼
  master implementation document (index of everything produced)
        │
        ▼
  understanding review (optional) → delivery summary
```

Two of the four stages are conditional: `pacing` decides whether Align runs, `mode` decides whether Build does. A `plan-only`, `per-feature` run is Align → Plan → Register; an `end-only`, `plan-and-implement` run is Plan → Build → Register.

Every skill also works on its own:

- **Have a whole requirement?** Start at `clean-start`. It settles `pacing` and `mode` before the first feature — answered at invocation or asked, never assumed — and `understanding-review` after the master document is written. `tests` is the exception: it is never asked, and stays `no` unless you raise it yourself. Then it runs the loop above until the scope is planned or implemented.
- **Want a plan without code?** Invoke `clean-architecture` directly. It reads the project's own rules first (`CLAUDE.md`, `.claude/rules/*.md`, `docs/architecture*.md`) and treats them as binding on anything technology-shaped — the Dependency Rule and the layer boundaries stay with `principles.md`. It picks between two plan shapes by scope: a *general* plan (layer by layer, phased) for anything that decomposes into several use cases, or a *feature* plan (one vertical slice, entity to endpoint) for a single use case.
- **Have a plan and want it built?** Invoke `clean-feature` with the plan's path. It treats the plan as a contract: mechanical gaps get filled in the project's dialect and recorded as deviations; structural defects stop the build and go back to planning rather than being worked around.
- **Feature built and the documents stale?** Invoke `clean-check` with the documents and the codebase. It verifies before it registers — never on a red build, never on file existence alone — and it never asks a question mid-run: anything it can't match or verify is left untouched and named in its registration report.

## Tech-specific guides

`tech-specific/` holds guides that pin the pack's technology-neutral rules to one stack. They extend the shared references rather than replace them — the layers and the Dependency Rule still come from `principles.md`. Point a skill at the guide for your stack, or copy the folder into your project and reference it from the plan.

Currently shipped: **Dart & Flutter** (`tech-specific/flutter/`).

| Document | Content |
| --- | --- |
| `tech-stack.md` | The chosen libraries and why: `flutter_bloc`, `get_it`, sealed `Result<T>`, `freezed`, `go_router`, Firebase, feature-first topology. |
| `clean-architecture-structure.md` | The full guide: layer-to-directory mapping, file contents and naming, package import rules, error handling, and a worked vertical slice. |
| `clean-architecture-minimalistic.md` | The same rules compressed to constraints and the import matrix, plus one vertical slice — for when the full guide is more context than the task needs. |
| `clean-architecture-testing.md` | Where tests live, the harness and doubles each layer takes, and the constraints that never bend. |

## Installation guide

This folder **is** the `clean-architecture` skill — its own `SKILL.md` is the planner, and the other three skills live inside it because they share its references. Copy the folder in as `clean-architecture/`, then copy the three nested skill folders alongside it so each is discoverable on its own:

```
project-root/
└── .claude/
    └── skills/
        ├── clean-architecture/   ← this whole folder
        ├── clean-start/          ← copied out of it
        ├── clean-feature/        ← copied out of it, with its references/
        └── clean-check/          ← copied out of it, with its references/
```
