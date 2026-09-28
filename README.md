# Agent Skills

A collection of skills for AI coding agents, in the [Agent Skills](https://agentskills.io/) format.

Each skill is a folder with a `SKILL.md`; some carry `references/`.

## Product development

Turns a raw requirement into a prioritized plan. `product-development/`

| Skill | Function |
| --- | --- |
| **req-to-scope** | Decomposes a requirement into an unprioritized features breakdown with dependencies. |
| **scope-to-priority** | Prioritizes a features breakdown into a development plan. MoSCoW by default; also P-tiers, RICE, Kano, value-vs-effort, ranked order. |

## Software engineering

Carries that plan to working code under Clean Architecture. `software-engineering/`

| Skill | Role | Function |
| --- | --- | --- |
| **clean-start** | Orchestrator | Traverses a requirement feature by feature, in priority order, through Align → Plan → Build → Register, tied together by a master implementation document. |
| **clean-architecture** | Planner | Produces the plan document — a phased layer-by-layer plan, or one feature as a vertical slice. Plans only; writes no production code. |
| **clean-feature** | Executor | Builds the slice inside-out (Domain → Application → Adapters → Wiring), with the Dependency Rule enforced at write time. |
| **clean-check** | Verifier | Proves a feature is implemented against the codebase, then marks its checkboxes in every document. Marking is its only edit. |
| **session-handover** | Protocol | Saves an in-progress multi-stage workflow into one handoff document, and resumes from it in a fresh session. |

`clean-architecture/tech-specific/` pins the neutral rules to a stack. Currently shipped: **Dart & Flutter** — tech stack, full structure guide, a compressed variant, and testing.

See [clean-architecture/README.md](software-engineering/clean-architecture/README.md) for the pipeline diagram and installation.

## Employment

Builds a resume from raw career content, then tailors it to one job posting. `employment/`

| Skill | Function |
| --- | --- |
| **master-resume-builder** | Turns scattered career material into career records and a master resume, through a council of three: Screener, Surgeon, Stress Test. Never sees a job description. |
| **resume-review-council** | Tailors a resume to one job description and preps the interview, through a council of four: Scanner, Surgeon, Stress Test, Sparring Partner. |

Each council stage writes a handoff file, so a session can stop after any member and resume in a fresh one.

## Installation guide

Copy a skill folder into your agent's project skills directory, or into its user-level skills directory to make it global. Nested skills (`clean-start`, `clean-feature`, `clean-check`) are copied out alongside their parent.
