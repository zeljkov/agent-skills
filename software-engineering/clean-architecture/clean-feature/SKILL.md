---
name: clean-feature
description: Execute a Clean Architecture feature implementation plan — the document the clean-architecture skill produces — as working code: one vertical slice built inside-out through every layer (Domain → Application → Interface Adapters → Frameworks & Drivers), with the Dependency Rule enforced at write time and tests written only where the plan asks for them. Use whenever the user has a feature implementation plan and wants it built — "implement this plan", "build this feature from its plan", "execute plans/clean-architecture-*.md" — and whenever a orchestrator skill (e.g. clean-start) hands over an implementation brief. If no plan exists yet, produce one first with clean-architecture; for a whole requirement or multi-feature epic, use clean-start.
argument-hint: <path to a feature implementation plan — or a orchestrator's implementation brief>
---

# Clean Feature — Feature Plan → Working Vertical Slice

Turn a finished **feature implementation plan** into a working vertical slice through every Clean Architecture layer. This skill is the **executor** of the Clean Architecture approach: it builds, it does not decide. Plans come from the clean-architecture skill; multi-feature runs are conducted by clean-start; verification and registration belong to clean-check. One skill, one job: build the slice the plan describes, the way the plan describes it.

The rules the code must obey live in this skill's references, and they bind the code exactly as they bind the plans:

- [references/principles.md](references/principles.md) — the ground rules: the four layers, the Dependency Rule, boundary crossing through inner-layer-owned ports, DTOs across boundaries, where logic lives. Read it first if you are not already applying its rules from memory in this conversation. When the plan and these rules conflict, the plan is wrong — see Step 3.
- [references/core-concept.md](references/core-concept.md) — the canonical directory shape and the boundary-crossing pattern at a glance; reach for it when you need the shape rather than the full rules.
- [references/feature-plan.md](references/feature-plan.md) — the structure of the plan document you are executing; the section numbers used below (§2, §5, §8…) are its.
- [references/plan-checklist.md](references/plan-checklist.md) — reused at Step 4 as the audit list for the *built* slice, not just the plan.

## Step 0 — Determine the operating mode

- **Interactive** — a user invoked this skill directly with a plan path (or a plan pasted inline). Converse normally: resolve the plan's open questions with them before building, confirm consequential calls, deliver conversationally.
- **Orchestrated** — a orchestrator (such as the clean-start skill) instantiated this skill as a subagent and passed an **implementation brief** (below). There is no user at the other end of this session — the orchestrator owns the conversation. Therefore: **never stop to ask a question mid-run.** Where interactive mode would ask, make the most defensible reading, record it, and surface it in the return contract. A subagent that blocks stalls the run; one that guesses silently ships code nobody agreed to. Recording and returning is the only correct middle.

Detect the mode by the input's shape: an implementation brief (plan path + verbatim feature entry + prior-plan paths) means orchestrated; a plan path or free-form prose from a person means interactive. If a direct user hands you a brief-shaped input, treat it as interactive — you can still ask them things.

If the input is only a **feature description with no plan document**, do not plan-and-build in one breath — that re-creates the orchestration this skill deliberately gave up. Say so, and produce the plan first via the clean-architecture skill (its **specific** starting point); once the plan exists and the user has seen it, execute it with this skill. If the description turns out to be several use cases, that is clean-start territory — say that instead.

## The orchestrator's implementation brief (orchestrated mode)

The brief contains exactly these, and each one changes what you do:

1. **The feature implementation plan's path** — the contract. Everything you build traces to a section of it.
2. **The feature's entry from the breakdown, verbatim** — the scope. If the plan and the entry disagree about scope, that is a plan defect to return, not a choice to make.
3. **Paths of every feature implementation plan already produced in this run** — the conventions already in force: stack, layer layout, naming, ports already defined, entities already modeled. Together with whatever code earlier features produced, these are the dialect your slice must match.

If a brief arrives with pieces missing — no plan path, no prior-plan paths on a non-first feature — do not guess around the gap: note it and return it as a blocker. The orchestrator promised the plan was ready to execute; hold it to that.

## Step 1 — Absorb the contract

Read, before writing any code:

1. **The plan, in full.** Note its implementation order (§8), its result-type outcomes (§5), its error-to-transport mappings (§6), whether §7 names tests or reads "None — tests not requested", and the reference slice its Context (§2) points at. From here on the plan is the contract — deviations happen only visibly, through Step 3.
2. **The codebase's dialect.** Open the reference slice §2 names, plus a neighboring slice or two: folder layout, naming pattern, error style, how boundaries are crossed today. A slice that works but looks foreign is a defect here. In orchestrated mode, the earlier feature plans from the brief are part of this dialect even where no code exists yet.
3. **The plan's open questions and assumptions (§1).** In interactive mode, resolve them with the user now — each one is a decision about to become code, and it should be theirs. Ask decision-shaped questions with concrete options, not open-ended ones, and write the answers back into the plan before building on them. In orchestrated mode these were the orchestrator's to settle before handing over; for any still open, take the most defensible reading, record it in the plan and the return contract — unless it is so structural that any guess risks rework across layers, in which case return it as a blocker rather than build on sand.

Do not re-decide the plan. Its ports, entities, orderings, and mappings were argued through upstream — by clean-architecture's self-check and, in orchestrated runs, by the alignment the orchestrator ran. Disagreement with the plan is handled by Step 3, never by quietly building something else.

## Step 2 — Build the slice, inside-out

Follow the plan's implementation order (§8) step by step — prerequisites first, then inward-out, because each outer part depends on interfaces the inner part declares:

- **Domain** — the entities, value objects, invariants, domain events, and domain errors §4 specifies. No framework, no I/O, no imports from outer layers — entities decide.
- **Application** — the use case artifact and handler §5 specifies, orchestrating exactly the steps it lists, calling exactly the ports it names. Every outcome in the result type is produced by real code paths, not just the happy path. Input-shape validation lives here; business rules stay on the entity.
- **Interface Adapters** — the delivery endpoint and outbound implementations §6 specifies: request/response DTOs, each error outcome mapped to its transport response, repository/gateway implementations of the ports. Adapters translate — no business logic.
- **Wiring** — composition-root registration, so the slice runs end to end.
- **Tests, only where §7 names them.** A plan whose §7 reads "None — tests not requested" is built without tests, and that is a finished slice, not a shortcut: Clean Architecture requires testability, not tests (see the testing section of [references/principles.md](references/principles.md)). Do not add a test the plan does not name, do not leave a TODO for one, and do not report missing tests as deferred work. Testability itself is still binding: ports stay injectable, entities stay free of I/O, the handler stays constructible with doubles.

Discipline that applies at every step:

- **The Dependency Rule is checked at write time, not review time.** An import from an outer layer inside domain or application code is a bug even while everything builds and passes. Data crosses boundaries as DTOs or plain structures — never a domain entity handed outward, never a framework request or database row handed inward.
- **Where §7 names tests, they ride alongside the step they cover** (or lead it, if the project works test-first) — never a final batch. Either way, verify each step before starting the next, by whatever means the project offers: a compile, the build, a run of the slice.
- **Reuse before invention.** Use the ports and entities the plan names, in the shape earlier plans or code defined them. Needing a parallel abstraction the plan doesn't mention is a Step 3 event, not a workaround.

## Step 3 — When reality disagrees with the plan

Sooner or later the code will disagree with the document — a port method doesn't exist as assumed, an invariant conflicts with existing data, a mapping can't work as written, or the plan violates the ground rules in principles.md. Never silently drift; the plan and the code describing different architectures is the worst outcome this skill can produce. Classify the disagreement:

- **Mechanical gaps** — a name the plan left generic, a detail the dialect settles (folder, casing, test naming). Fill them in the project's dialect and record each in the plan as a noted deviation. No one needs to be stopped for these.
- **Structural defects** — a missing or misshapen port, a wrong invariant, an unmapped outcome, a Dependency Rule violation in the plan itself. In **interactive mode**: stop, update the plan first, and if the change touches anything the user confirmed, bring that specific decision back to them before continuing. In **orchestrated mode**: do not redesign the architecture from inside a build subagent — stop the affected step, describe the defect precisely (plan section, what must change, why), and return it as a **plan defect** in the return contract so the orchestrator can rerun planning and then rebuild. Finish whatever steps the defect does not touch, so the orchestrator loses as little as possible.

Either way, when the run ends, the plan document reflects what was actually built — deviations recorded, resolved questions answered in place — because every document downstream is derived from it.

## Step 4 — Verify and self-check

Finish with whatever verification the project actually has: the build always, the test suite if the project has one, architecture tests or an import linter if the plan or the project introduces them. **Never deliver on red** — on any of them. A project with no test suite verifies with a green build; that is a complete verification, not a partial one.

Then audit the built slice against the **Dependency Rule** and **Placement of logic** sections of [references/plan-checklist.md](references/plan-checklist.md), reading each line against the code rather than the plan. And check that every error outcome named in the use case's result type is mapped in the delivery adapter — the most common gap in implemented slices, same as in plans; where §7 named tests, each outcome must be covered by one too. Fix what the audit catches before delivering.

## Step 5 — Deliver

**Interactive mode:** summarize conversationally — what the slice does, where each layer's pieces live, the verification result, decisions made along the way, and anything deferred with its reason.

**Orchestrated mode:** end the run by returning a structured result — this is the contract the orchestrator consumes, so keep the exact shape:

```markdown
## Build result: <feature name>

- **Plan implemented:** <path>
- **Built:** <artifacts by layer, one line per layer — Domain / Application / Adapters / Wiring>
- **Verification:** build <green|red> · tests <green|red, count | none — not requested> · architecture tests <green|red|none>
- **Deviations recorded in the plan:** <mechanical gaps filled, one line each — "None" if none>
- **Plan defects found:** <section + what must change + why, for the orchestrator to replan — "None" if none>
- **Assumptions recorded:** <each open question resolved by defensible reading — "None" if none>
- **Blockers:** <missing brief pieces or anything preventing a green slice — "None" if none>
```

Write "None" rather than omitting a line, so the orchestrator never has to wonder whether an empty category was empty or forgotten. A red verification with its cause returned honestly beats a green claim the orchestrator's clean-check will disprove.
