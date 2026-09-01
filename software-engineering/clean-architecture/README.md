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

## How the skills fit together

```
requirement (features breakdown + development plan)
        │
        ▼
  clean-start ──── conducts the run, feature by feature, in priority order
        │
        ├─ Align ────► the grilling skill interviews the user until the feature's shape is agreed
        │              (per-feature pacing only)
        ├─ Plan ─────► clean-architecture → feature implementation plan (markdown)
        ├─ Build ────► clean-feature → working vertical slice, verification green
        │              (plan-and-implement mode only)
        └─ Register ─► clean-check → verified against the code, then annotated in every
                       document — the box is ticked only once code is green
        │
        ▼
  master implementation document (index of everything produced)
        │
        ▼
  understanding review (optional) → delivery summary
```

Two of the four stages are conditional: `pacing` decides whether Align runs, `mode` decides whether Build does. A `plan-only`, `per-feature` run is Align → Plan → Register; an `end-only`, `plan-and-implement` run is Plan → Build → Register.

Every skill also works on its own:

- **Have a whole requirement?** Start at `clean-start`. It settles `pacing` and `mode` before the first feature — answered at invocation or asked, never assumed — and `understanding-review` by the time the master document is written. `tests` is the exception: it is never asked, and stays `no` unless you raise it yourself. Then it runs the loop above until the scope is planned or implemented.
- **Want a plan without code?** Invoke `clean-architecture` directly. It reads the project's own rules first (`CLAUDE.md`, `.claude/rules/*.md`, `docs/architecture*.md`) and treats them as binding on anything technology-shaped — the Dependency Rule and the layer boundaries stay with `principles.md`. It picks between two plan shapes by scope: a *general* plan (layer by layer, phased) for anything that decomposes into several use cases, or a *feature* plan (one vertical slice, entity to endpoint) for a single use case.
- **Have a plan and want it built?** Invoke `clean-feature` with the plan's path. It treats the plan as a contract: mechanical gaps get filled in the project's dialect and recorded as deviations; structural defects stop the build and go back to planning rather than being worked around.
- **Feature built and the documents stale?** Invoke `clean-check` with the documents and the codebase. It verifies before it registers — never on a red build, never on file existence alone — and it never asks a question mid-run: anything it can't match or verify is left untouched and named in its registration report.

Five design decisions hold the pack together:

1. **There is no project-wide architecture stage.** The first feature's plan fixes the stack, the layer layout, the naming, and the ports; every later feature inherits those conventions because each planning and building subagent receives the paths of all earlier plans. Contradictions between plans are never left standing — the earlier plan is updated, visibly, with its reason.
2. **Planner and executor are delegated; the registrar is not.** `clean-architecture` and `clean-feature` run as subagents under `clean-start`; `clean-check` runs inline in the orchestrator's own stream, so the evidence behind every tick stays in context.
3. **Planner and executor share one operating pattern.** Both `clean-architecture` and `clean-feature` detect whether a person invoked them (interactive — ask, confirm, converse) or an orchestrator did (orchestrated — never stop to ask; make the most defensible call, record it, and return it in a structured result contract). That is what lets `clean-start` run unattended without any skill guessing silently.
4. **Registration is additive; nothing is rewritten.** Each document belongs to the skill that produced it — feature names and descriptions to the breakdown, priorities to the development plan, plan content to `clean-architecture`. Only two things write to them afterwards: Align, which records the agreed shape before planning, and `clean-check`, which ticks the box and may append the plan link and the date. Neither rewords a feature, moves it, or re-prioritizes it. A registrar that also tidied prose would silently rewrite decisions it never made, in the one place everything downstream trusts.
5. **Tests are opt-in, testability is not.** The four decisions above hold whether or not a run writes tests; all that changes is whether a plan's tests section names cases or reads "None — tests not requested". Nothing in the pack reports an absent test as a gap, a risk, or deferred work when nobody asked for one.

## Shared references

The ground rules live once, under `clean-feature/references/`, and bind plans and code alike:

| File | What it holds |
|---|---|
| `principles.md` | The rules every plan and slice must respect: the four layers, the Dependency Rule, ports and adapters, DTOs across boundaries, where logic lives, the opt-in testing policy, and the anti-over-engineering caveat. |
| `core-concept.md` | The canonical directory shape and the boundary-crossing pattern at a glance. |
| `general-plan.md` | Template and guidance for the whole-requirement, layer-by-layer plan. |
| `feature-plan.md` | Template and guidance for the single-feature vertical-slice plan — the document `clean-feature` executes, section by section. |
| `plan-checklist.md` | The self-check both skills run before delivering: `clean-architecture` walks the finished plan against it; `clean-feature` audits the built code against its Dependency Rule and placement-of-logic sections. |

`clean-check` carries two of its own instead, since they describe documents rather than code: `document-structure.md` (where the checkboxes live in each of the four document types, how a feature is matched across them, and which items — area headings, out-of-scope entries, "Won't have" entries — deliberately carry no box) and `check-criteria.md` (what evidence earns a tick, and why red and unknown both mean no tick).

## Tech-specific guides

`tech-specific/` holds guides that pin the pack's technology-neutral rules to one stack. They extend the shared references rather than replace them — the layers and the Dependency Rule still come from `principles.md`. Point a skill at the guide for your stack, or copy the folder into your project and reference it from the plan.

Currently shipped: **Dart & Flutter** (`tech-specific/flutter/`).

| File | What it holds |
|---|---|
| `tech-stack.md` | The chosen libraries and why: `flutter_bloc`, `get_it`, sealed `Result<T>`, `freezed`, `go_router`, Firebase, feature-first topology. |
| `clean-architecture-structure.md` | The full guide: layer-to-directory mapping, file contents and naming, package import rules, error handling, and a worked vertical slice. |
| `clean-architecture-minimalistic.md` | The same rules compressed to constraints and the import matrix, plus one vertical slice — for when the full guide is more context than the task needs. |
| `clean-architecture-testing.md` | Where tests live, the harness and doubles each layer takes, and the constraints that never bend. |

## Installation

The four skill folders sit next to this file. Copy them into the project you want them in:

```
project-root/
└── .claude/
    └── skills/
        ├── clean-start/
        ├── clean-architecture/
        ├── clean-feature/
        └── clean-check/
```

Keep each skill's `references/` folder with it — the SKILL.md files link into it by relative path. Bring `tech-specific/` along too if you work in the stack it covers.

You don't have to invoke the skills explicitly — once installed, the tool picks the right one automatically when you say things like "break down this requirement", "plan these features", "implement this plan", or "build this feature".

## Try it

Agent will execute the plan as written: the domain change with its invariants, the command and handler with every outcome in its result type, the endpoint with its error-to-response mappings, the wiring — then run the project's verification and refuse to deliver on red. Ask for tests and the plan carries them per layer; say nothing and it carries none. Once it's green, `/clean-check` verifies the slice against its plan and ticks it off in the features breakdown, the development plan, and the master implementation document. No plan yet? `/clean-architecture snooze a todo until a given date` produces one first. A whole backlog? `/clean-start` with your features breakdown and development plan runs the entire loop.

## Customizing

Each skill is a plain Markdown file (`SKILL.md`, plus the shared templates under `clean-feature/references/` and `clean-check`'s own two). Renamed your layers, prefer records everywhere, use a different test stack? Edit the templates once and every future plan and slice follows suit. The skills are the executable version of your team's conventions doc.

---

Built for Clean Architecture development by [Zeljko Vulovic](https://www.linkedin.com/in/zeljko-vulovic/).
