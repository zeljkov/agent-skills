---
name: clean-start
description: Plan or implement a provided requirements as the starting point (or major extension) of a Clean Architecture project, by iterating through the requirement features based on priorities and using the Clean Architecture (or layered/onion/hexagonal architecture) implementation plan provided by the clean-architecture skill for every requirement point. Depending on whether the user requests the plan or the solution, provide Clean Architecture implementation plans and/or implementations — using the clean-feature skill to provide implementations, then the clean-check skill to verify and register the finished step back into the requirement documents, and finally producing a master implementation document that ties every feature to its plans. Always establish how the user wants the run paced — stopped at each feature, or run through to a single total review at the end — asking them if they did not already say so when calling the skill, and recording the question and its answer either way. When it is feature by feature, build phase-by-phase, constantly communicating with the user to request decisions or confirm understanding of the phase before proceeding to planning and/or implementation. Use this whenever the user has requirements and wants them built out, planned for implementation, turned into per-feature implementation plans, or started as a Clean Architecture (layered/onion/hexagonal) codebase — including when they just say "implement this plan", "start building this", or "plan these features".
argument-hint: <requirement: features breakdown + development plan>
---
# Clean Start — Requirement → (Agreed) Plan → (Working Code)

Users can provide the necessary details during the invocation of this skill; otherwise, they will be asked to clarify the following:

1. Alignment process activation - confirms whether you will interview the user about each feature until a shared understanding is reached
2. Implement process activation - confirms whether this skill will produce only a feature implementation plan or proceed to actual implementation 

**Print every setting as a question-and-answer pair — the ones you asked, and the ones the user answered when calling the skill.** For the latter, print the question anyway, then their answer, marked *answered at invocation*.

The user can change any setting mid-run ("stop bugging me", "actually implement the rest"). Honor it from the next feature onward and log the change like any other answer. Switching from `plan-only` to `plan-and-implement` partway does not retroactively build the earlier features — say so, and offer to run them through clean-feature skill afterwards.

**The input requirement must consist of the following documents:** — read both in full before anything else is done:
1. **features breakdown** — features named in domain language, grouped by area, with dependencies (`*-scope-<date>.md`)
2. **development plan** — the same features carrying priorities under a named method (`*-prioritization-<date>.md`)

If the user fails to provide the required documents, execution must stop; in that case inform the user why it stopped.

Iterating through the requirements represents traversing that feature breakdown and development plan, feature by feature, in the priority order set by the development plan.

Iterate through the requirements, and plan or implement a whole feature in four strictly ordered stages:

1. **Align** — interview the user relentlessly until you reach a shared understanding using grilling skill
2. **Plan** — the clean-architecture skill produces (layer-by-layer, phased) feature implementation plan
3. **Build** — proceed with implementation: the clean-feature skill implements feature implementation plan
4. **Register** — the clean-check skill verifies the step and writes it back into the two source documents

Two of the four are conditional, and on different settings: 
- `pacing` decides whether Align runs
- `mode` decides whether Build does
- a `plan-only`, `per-feature` run is Align → Plan → Register
- an `end-only`, `plan-and-implement` run is Plan → Build → Register

Then, once the list is exhausted, a **master implementation document** indexes what was done and points at every artifact.

There is no separate project-wide architecture stage. Each feature's plan decides its own architecture, so the first feature through the loop sets the stack and the layer conventions and every later feature inherits them. Phase 2 must pass each subagent the earlier feature plans; without them, each feature invents its own architecture.

## Session settings

Three settings govern the whole run, and none of them is ever assumed. Each one must be either **answered during the invocation of this skill** or **asked**.

| Setting | Values | Meaning |
| --- | --- | --- |
| `pacing` | `per-feature` / `end-only` | whether each feature runs its Align gate — confirmed before anything is planned — and closes with the user's go-ahead, or the run goes through to one total review at the end |
| `understanding-review` | `yes` / `no` | whether, after the master document, the user is walked feature by feature to confirm shared understanding; asked at Step 3 |
| `mode` | `plan-only` / `plan-and-implement` | whether each feature stops at its implementation plan, or goes on to clean-feature and produces the implementation |

**Whatever the invocation did not settle, ask** — name a recommended default (`per-feature`, `plan-and-implement`, `yes` for a first run) with each question, but do not act on a default that went unanswered. **Do not start the first feature until the answers are provided.**

## Reporting the user

As you work, report:

- every other question you ask and the answer you get;
- each session setting as a question and its answer, including settings the user answered when calling the skill (write the question anyway, then their answer, marked *answered at invocation*);
- each feature's report, at Phase 5;
- any deviation from a plan, and any correction the user makes.

## Step 1 — traversing the provided plan, feature by feature

Traverse the provided plan in the **development plan's order**: and within a category in dependency order — a feature never runs before something it depends on. 
Features the development plan excluded (MoSCoW "Won't have", or the method's equivalent) are not built; list them once at the end as deliberately skipped.

Plan or implement an each feature, running these steps in order:

### Phase 1 — Align on the feature (`per-feature` pacing only)

Align runs in a **grilling** subagent: it interviews the user, writes the outcome into the source documents, and returns the feature's agreed shape and the record of what it wrote.

In `end-only` pacing, skip this step entirely — the report at Phase 5 is what the user gets instead.

Otherwise, stop here and align before the feature is planned. This is a gate, not a courtesy: no plan before explicit sign-off on the shape of the thing being planned.

Nothing has been decided yet — that is the point of stopping here. The breakdown names the feature, describes it and lists its dependencies; it does not say where its boundaries fall, how it behaves when things fail, which entities it splits into, which ports it needs, or how far it is meant to reach. Phase 2 will settle every one of those by inference if you let it, and each inference is cheaper to correct now than after a plan document exists and later features have inherited it.

Play your reading of the feature back compactly: what you understand it to do, what you take to be in and out of its scope, what the breakdown leaves open for the plan to decide, the assumptions you would otherwise proceed on, and where it touches features already built. Then ask about the one or two things that could plausibly differ. Ask decision-shaped questions with concrete options ("should a failed payment retry or fail loudly?"), not open ones ("any thoughts on this feature?"). Do not ask what the breakdown, the development plan, the codebase, or an earlier answer already settles, and do not ask a question whose every possible answer leads to the same plan — make that call yourself and state it in the playback instead.

Everything settled here is an input to Phase 2: carry the answers into the subagent's brief so the plan is built on them rather than re-deciding them. Where an answer contradicts a plan already produced for an earlier feature, that is not a local edit — go back to that feature's Phase 2, update its plan (and, in `plan-and-implement` mode, the code it produced), and say which finished features it affects.

If the user pushes back on something, don't just comply — surface the trade-off they may not see, then let them decide, and record the decision with its reason so Phase 2 receives it. Silence, partial answers, or unresolved corrections do not open the gate; if the user is unavailable, stop and wait rather than guessing.

### Phase 2 — Plan the feature (clean-architecture subagent)

Load a subagent that runs the **clean-architecture** skill on this one feature, using its **single-feature / use-case** starting point rather than a whole-scope one.

Give the subagent exactly:

- the feature's entry from the breakdown, **verbatim** — name, description, dependencies;
- its priority label from the development plan;
- the paths of both source documents, and the feature's Phase 1 alignment record in them — required reading, not background: it is the agreed shape the plan is built on;
- **the paths of every feature implementation plan already produced in this run**, and a one-line note of the conventions they established — stack, layer layout, naming, ports already defined, entities already modeled;
- the `mode`, so the plan states whether it is a document to be executed later or immediately.

Nothing else. A subagent given the whole conversation re-decides project-level questions inside a single feature.

Let clean-architecture run its full process: explore the existing codebase for conventions, extract the entities and use cases this feature needs, write the plan document, run its self-check. Do not trim it to move through the list faster — the plan document is the input to every later step, and in `plan-only` mode it is the feature's entire deliverable.

It returns the **feature implementation plan** path (a markdown document — clean-architecture names it), the decisions and assumptions it made, and anything it needs from the user.

**The first feature needs two extra checks.** Its plan fixes the stack, the layer boundaries, and the ports for everything after it, so read it yourself before it goes any further, and raise with the user any choice that looks wrong for the rest of the breakdown — Align has already run, and nothing else puts that plan in front of them before it is built. If the stack supports an architecture test or an import linter, have it introduced here so the Dependency Rule is enforced automatically for every later feature.

**When a later feature contradicts an earlier plan** — it needs a port shaped differently, an entity split, a convention broken — do not just let the new plan differ. Stop, update the earlier feature plan (and, in implement mode, the code it produced), log the deviation with its reason, and tell the user which finished features are affected. Never leave two feature plans describing incompatible architectures.

In `plan-only` mode there is nothing to build: the plan is this feature's deliverable, so go straight to Register, skipping Phase 3.

### Phase 3 — Implement the feature — clean-feature subagent (`plan-and-implement` only)

Spawn a subagent that runs the **clean-feature** skill to build what the plan just specified. Give it the feature implementation plan path, the feature entry verbatim, and the paths of the earlier feature plans. Tell it to implement the plan as written, not to re-decide it.

It builds in the plan's order, from the inside out: Domain entities with their invariants; then Application use cases with their ports, tested against test doubles; then the adapters and the composition root wiring for this feature. The first feature therefore produces one working path from the outside in to the database and back; later features add to that structure.

It returns what was built, where, and whether the build and tests are green. **Do not move on while red.** If implementation reveals the plan was wrong — a library cannot do what it assumed, an invariant does not hold, a port is missing — stop, return to Phase 2 to fix the plan, then rebuild. Never let the code diverge from its plan; every document this skill produces is generated from those plans.

### Phase 4 — Register the step — clean-check subagent

Load a subagent that runs the **clean-check** skill to close out the step: verify what was produced against the feature's plan and the Dependency Rule, confirm the feature's stated verification actually holds, and then **register the feature back into the two source documents**.

Registration is additive annotation only. Phase 1 is the only phase that changes what a feature *says*; Phase 4 only marks that it was built.

- **May** append a link to the feature's implementation plan on that feature's line; record the date; and, in `plan-and-implement` mode only, tick the checkbox `- [ ]` → `- [x]` once build and tests are green.
- **Must not** reword a feature, move it, re-prioritize it, add a feature, edit any other section, or touch the Phase 1 alignment record. A feature planned but not implemented stays unticked — the checkbox means delivered, not discussed.

Annotated line, in both documents:

```markdown
- [x] **<Feature name>** — <description, unchanged> *(Depends on: …)* *(Priority: …)* *(Plan: [<feature-plan filename>](<path>) — implemented 2026-08-25)*
```

In `plan-only` mode the tail reads `— planned 2026-08-25` and the box stays empty.

If clean-check fails the feature — a Dependency Rule violation, a red test, a plan that contradicts an earlier one — do not register it. Fix it (back through Phase 2 if the plan is wrong, Phase 3 if the code is), then re-check. Registration asserts in both source documents that the step was verified, so never register an unverified feature.

### Phase 5 — Checkpoint

Print the feature's report:

```markdown
## <timestamp> — Feature: <name> (<priority>)

- **What it does:** <one or two sentences, from the feature plan>
- **Implementation plan:** <path>
- **Key decisions:** <what the plan decided that the breakdown didn't dictate>
- **Built:** <what exists now, or "plan only — no code">
- **Verified:** <clean-check result — build/tests/Dependency Rule>
- **Registered in:** <breakdown path>, <development plan path>
- **Next:** <the next feature, and why it's next>
```

Then, depending on `pacing`:

- `per-feature` — present the report and ask whether to go on to the next feature. The feature's shape was already argued through at Align, so this is a closing confirmation, not a second interview — but Align ran before the plan existed, so call out what the plan decided on its own, and say explicitly where the plan or the code diverges from what the user signed off on, rather than letting the report imply agreement. Do not start the next feature before the user replies.
- `end-only` — do not stop and do not ask. Present the report as information and continue straight into the next feature. The user can interrupt at any time; say so once, at the first feature, not after every one.

The two per-feature stops do different jobs: **Align settles the feature's shape before it is planned; the checkpoint closes out the plan and whatever was built from it.** In `plan-only` mode the checkpoint is the only place the user ever sees the plan, so run Align in full and let the checkpoint report the plan's key decisions rather than shrinking to a path.

Two things interrupt regardless of pacing: a contradiction between feature plans (Phase 2), and a correction that invalidates something the user already confirmed. `end-only` means "don't stop for routine progress", not "don't stop when the agreed shape changed".

**Parallelism.** Features that depend on nothing in flight may run through Phase 2, Phase 3 and Phase 4 in parallel subagents — but only in `end-only` pacing (`per-feature` is serial by definition), and never before the first feature has completed, since the first plan is what the others inherit their conventions from. Never parallelize across a dependency edge.

## Step 2 — The master implementation document

When the loop is done, write `<work-name>-implementation-<YYYYMMDD>.md` next to the source documents. It is deliberately simple: an index, not another plan. Its job is that six months from now, someone can start from one file and reach everything else.

```markdown
# Master Implementation: <short name of the work>

Built from `<breakdown filename>` and `<development plan filename>`, feature by feature. Mode: <plan-only | plan-and-implement>.

## Source documents

| Document | Path | What it holds |
|---|---|---|
| Features breakdown | <path> | What was to be built |
| Development plan | <path> | Priority order |
| Interaction log | <path> | Questions, answers, decisions, deviations |

## Features

| # | Feature | Priority | Status | Implementation plan |
|---|---|---|---|---|
| 1 | <name> | <label> | Implemented / Planned | [<filename>](<path>) |

## Architecture as built

One short paragraph: the stack and layer conventions the first feature established, where they live, and any place a later feature had to bend them (with a pointer to the plan that records why).

## Not built

- **<Feature name>** — <priority label / excluded in the development plan> — <why>

## Deferred and open

- <anything left unfinished, with its reason and where it is recorded>
```

Status is exactly what clean-check registered — never "implemented" for a feature that was only planned.

## Step 3 — Understanding review

If `understanding-review` was not pre-answered, ask it now, and log the question and answer either way: does the user want to be walked through the features one by one, or to accept them all? This checks understanding, not implementation — what each feature is for, not whether the code works.

**No** — go to *Delivering*.

**Yes** — for each feature, in priority order: say what you understand it to do, what is in and out of its scope, and what its plan assumed. Ask whether that matches. When it doesn't, correct that feature's plan and any earlier plan it touches, log which built features are affected, tell the user what needs rebuilding, and carry on to the next feature.

## Architecture discipline while coding

Applies whenever clean-feature is building (`plan-and-implement` mode).

The Dependency Rule is checked at write time, not review time: an import from an outer layer inside domain or application code is a bug even when the tests pass. Business invariants go on entities, orchestration in use cases, translation in adapters — exactly where the feature's plan placed them. A feature's plan is also bound by what is already built: reuse the ports and entities earlier plans defined instead of adding parallel ones, and when reuse does not fit, change the earlier plan at Phase 2 rather than working around it.

## Delivering

Done means: every in-scope feature has an implementation plan; in implement mode, build green and all tests green; both source documents annotated to point at those plans; and the master implementation document written.

Close with a short summary for the user — features planned and implemented, features skipped and why, decisions made during the run and which ones they were consulted on, contradictions between plans and how they were resolved, and anything deferred with its reason. Name the master implementation document last, as the place to start from next time.
