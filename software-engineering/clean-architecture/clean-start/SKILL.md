---
name: clean-start
description: Plan or implement a provided requirement as the starting point (or a major extension) of a Clean Architecture project, iterating features based on priorities and producing a Clean Architecture (or layered/onion/hexagonal architecture) feature implementation plans and, optionally, the working implementations, tied together by a master implementation document. Delegates planning to clean-architecture, building to clean-feature, and verification to clean-check. Use this whenever the user has a requirement with a breakdown and priorities and wants it built out, planned, or turned into features implementation plans — including when they just say "implement the plan", "start building", or "plan these features".
argument-hint: <requirement: features breakdown and development plan>
---

# Clean Start — Requirement → (Agreed) Plan → (Working Code)

Use a procesed requirement — its features breakdown and its development plan — and carry it, iterating feature-by-feature and in priority order, through alignment, planning, implementation, and verification, until the whole scope is planned or implemented and a resulting master implementation document ties everything together.

Work as the run's **orchestrator, not its craftsman**. Plans come from the clean-architecture skill, implementations from clean-feature, verifications from clean-check. What this skill owns is the sequence, the settings, the conversation with the user, and the record that binds the artifacts to the requirement they came from.

## Inputs

Users can provide the necessary details during the invocation of this skill; otherwise, they will be asked to clarify the following:

1. Alignment process activation - confirms whether you will interview the user about each feature until a shared understanding is reached
2. Implement process activation - confirms whether this skill will produce only a feature implementation plan or proceed to actual implementation
3. Tests activation - confirms whether the run's plans and slices include tests, which are off unless asked for 

The requirement arrives as two documents. Read both in full before anything else happens:

1. **features breakdown** (`*-scope-<date>.md`) — features named in domain language, grouped by area, with dependencies
2. **development plan** (`*-prioritization-<date>.md`) — the same features carrying priorities under a defined method

If either document is missing, stop and tell the user why: the run consists of traversing these two documents, and without them there is nothing to traverse.

## Session

Traversing the requirement means iterating the breakdown and the development plan together, feature by feature, in the order the development plan sets. 

Each feature passes through four strictly ordered stages:

1. **Align** — the grilling skill interviews the user until a shared understanding of the feature is reached
2. **Plan** — the clean-architecture skill produces (layer-by-layer, phased) feature implementation plan
3. **Build** — proceed with implementation: the clean-feature skill implements feature implementation plan
4. **Register** — the clean-check skill verifies the step and writes it back into the two source documents

Two of the four are conditional, each on a different setting:

- `pacing` decides whether Align runs
- `mode` decides whether Build does
- a `plan-only`, `per-feature` run is therefore Align → Plan → Register
- an `end-only`, `plan-and-implement` so run is Plan → Build → Register

Once the list is exhausted, a **master implementation document** indexes what was done and points at every artifact.

There is deliberately no project-wide architecture stage. Each feature's plan decides its own architecture, so the first feature through the loop fixes the stack and the layer conventions, and every later feature inherits them. Phase 2 must therefore hand each subagent the plans of the features that came before it; deprived of them, every feature invents an architecture of its own.

## Session settings

Four settings govern the whole run, and none of them is ever assumed. Each must be either **answered at invocation of this skill** or **asked**.

| Setting | Values | Meaning |
| --- | --- | --- |
| `pacing` | `per-feature` / `end-only` | whether each feature opens with its Align gate — confirmed before anything is planned — and closes with the user's go-ahead, or the run proceeds uninterrupted to one total review at the end |
| `understanding-review` | `yes` / `no` | whether, after the master document, the user is walked through the features one by one to confirm shared understanding; asked at Step 3 if still open |
| `mode` | `plan-only` / `plan-and-implement` | whether each feature stops at its implementation plan, or continues into clean-feature and produces the implementation |
| `tests` | `no` / `yes` | whether plans and slices in this run include tests. Clean Architecture requires testability, not tests, so this defaults to `no` — see the testing section of `clean-feature/references/principles.md`. On `no`, every plan's §7 reads "None — tests not requested", no slice is built with tests, and a missing test is never reported as a gap, a risk, or deferred work. |

**Whatever the invocation did not settle, ask.** — name a recommended default with each question (`per-feature`, `plan-and-implement`, `no` for `tests`, and `yes` for `understanding-review` on a first run) — but never act on a default that went unanswered. **Do not start the first feature until `pacing`, `mode`, and `tests` are settled**; `understanding-review` may wait until Step 3, where it is asked if still open.

`tests` is the one setting with a standing answer: ask it once, and if the user gives no answer either way, the run proceeds with `no`. It is the only default that may be acted on unanswered, because writing tests nobody asked for is the costlier mistake.

**Print every setting as a question-and-answer pair** — the ones you asked, and the ones the user answered when calling the skill. For the latter, print the question anyway, then their answer, marked *answered at invocation*.

The user may change any setting mid-run ("stop bugging me", "actually implement the rest"). Honor the change from the next feature onward and log it like any other answer. Switching from `plan-only` to `plan-and-implement` partway does not retroactively build the earlier features — say so, and offer to run them through clean-feature afterwards.

## Reporting to the user

As the run proceeds, report:

- every question you ask and the answer you receive;
- each session setting as a question-and-answer pair, including those settled at invocation (the question written out, then the answer, marked *answered at invocation*);
- each feature's report, at Phase 5;
- every deviation from a plan, and every correction the user makes.

## Step 1 — traversing the provided plans, feature by feature

Traverse the provided features in the **development plan's order**, and within a category in dependency order — a feature never runs before something it depends on. Features the development plan excluded (MoSCoW "Won't have", or the method's equivalent) are not built; list them once at the end as deliberately skipped.

Plan or build feature-by-feature, running these phases in order:

### Phase 1 — align on the feature (`per-feature` pacing only)

Align runs in a **grilling** subagent: it interviews the user, writes the outcome into the source documents, and returns the feature's agreed shape together with a record of what it wrote.

In `end-only` pacing, skip this phase entirely — the report at Phase 5 is what the user gets instead.

Otherwise, stop here and align before the feature is planned. This is a gate, not a courtesy: no plan exists before explicit sign-off on the shape of the thing being planned.

Nothing has been decided yet — that is the point of stopping here. The breakdown names the feature, describes it, and lists its dependencies; it does not say where its boundaries fall, how it behaves when things fail, which entities it splits into, which ports it needs, or how far it is meant to reach. Phase 2 will settle every one of those by inference if you let it, and each inference is cheaper to correct now than after a plan document exists and later features have inherited it.

Play your reading of the feature back compactly: what you understand it to do, what you take to be in and out of its scope, what the breakdown leaves open for the plan to decide, the assumptions you would otherwise proceed on, and where it touches features already built. Then ask about the one or two things that could plausibly differ. Ask decision-shaped questions with concrete options ("should a failed payment retry or fail loudly?"), not open ones ("any thoughts on this feature?"). Do not ask what the breakdown, the development plan, the codebase, or an earlier answer already settles, and do not ask a question whose every possible answer leads to the same plan — make that call yourself and state it in the playback instead.

Everything settled here is an input to Phase 2: carry the answers into the subagent's brief so the plan is built on them rather than re-deciding them. Where an answer contradicts a plan already produced for an earlier feature, that is not a local edit — return to that feature's Phase 2, update its plan (and, in `plan-and-implement` mode, the code it produced), and say which finished features it affects.

If the user pushes back on something, do not simply comply — surface the trade-off they may not see, let them decide, and record the decision with its reason so Phase 2 receives it. Silence, partial answers, and unresolved corrections do not open the gate; if the user is unavailable, stop and wait rather than guess.

### Phase 2 — plan the feature (clean-architecture subagent)

Instantiate a subagent that runs the **clean-architecture** skill on this one feature, using its **single-feature / use-case** starting point rather than a whole-scope one.

Give the subagent exactly:

- the feature's entry from the breakdown, **verbatim** — name, description, dependencies;
- its priority label from the development plan;
- the paths of both source documents, and the feature's Phase 1 alignment record within them — required reading, not background: it is the agreed shape the plan is built on;
- **the paths of every feature implementation plan already produced in this run**, with a one-line note of the conventions they established — stack, layer layout, naming, ports already defined, entities already modeled;
- the `mode`, so the plan states whether it is a document to be executed later or immediately;
- the `tests` setting, which decides §7 of the plan and nothing else.

Nothing else. A subagent handed the whole conversation re-decides project-level questions inside a single feature.

Let clean-architecture run its full process: explore the existing codebase for conventions, extract the entities and use cases this feature needs, write the plan document, run its self-check. Do not trim it to move through the list faster — the plan document is the input to every later step, and in `plan-only` mode it is the feature's entire deliverable.

It returns the **feature implementation plan** path (a markdown document — clean-architecture names it), the decisions and assumptions it made, and anything it needs from the user.

**The first feature demands two extra checks.** Its plan fixes the stack, the layer boundaries, and the ports for everything after it — so read it yourself before it goes any further, and raise with the user any choice that looks wrong for the rest of the breakdown; Align has already run, and nothing else puts that plan in front of them before it is built on. And if the stack supports an architecture test or an import linter, offer to have it introduced here, so the Dependency Rule is enforced automatically for every later feature — it checks boundaries rather than behavior, so it is available even in a `tests: no` run, but it is the user's call either way.

**When a later feature contradicts an earlier plan** — it needs a port shaped differently, an entity split, a convention broken — do not let the new plan quietly differ. Stop, update the earlier feature's plan (and, in implement mode, the code it produced), log the deviation with its reason, and tell the user which finished features are affected. Never leave two feature plans describing incompatible architectures.

In `plan-only` mode there is nothing to build: the plan is this feature's deliverable, so go straight to Register, skipping Phase 3.

### Phase 3 — Implement the feature (clean-feature subagent, `plan-and-implement` only)

Instantiate a subagent that runs the **clean-feature** skill to build what the plan just specified. Give it the feature implementation plan's path, the feature's entry verbatim, and the paths of the earlier feature plans. Tell it to implement the plan as written, not to re-decide it.

It builds in the plan's order, from the inside out: Domain entities with their invariants; then Application use cases with their ports; then the adapters and the composition-root wiring for this feature. Tests appear only where the plan's §7 names them, which happens only in a `tests: yes` run. The first feature therefore produces one working path from the outside in to the database and back; every later feature adds to that structure.

It returns what was built, where, and whether the project's verification is green — the build always, the test suite where the run has one. **Do not move on while red.** A `tests: no` run verifies on a green build, and that is a complete verification, not a partial one. If implementation reveals the plan was wrong — a library cannot do what it assumed, an invariant does not hold, a port is missing — stop, return to Phase 2 to fix the plan, then rebuild. Never let the code diverge from its plan; every document this skill produces is derived from those plans.

### Phase 4 — register the step (clean-check, inline)

Run the **clean-check** skill **in this stream, not in a subagent** — registration is the orchestrator's own assertion, so its evidence stays in the orchestrator's context. Give it the two source documents' paths, the feature implementation plan, the feature entry verbatim, and the codebase root: it verifies what was produced against the plan and the Dependency Rule, confirms the feature's stated verification holds, and then **registers the feature back into the provided source documents**.

Registration is additive annotation only. Phase 1 is the only phase that changes what a feature *says*; Phase 4 merely marks that it was built.

- **May** append a link to the feature's implementation plan on that feature's line; record the date; and, in `plan-and-implement` mode only, tick the checkbox `- [ ]` → `- [x]` once the project's verification is green.
- **Must not** reword a feature, move it, re-prioritize it, add a feature, edit any other section, or touch the Phase 1 alignment record. A feature planned but not implemented stays unticked — the checkbox means delivered, not discussed.

The annotated line, identical in both documents:

```markdown
- [x] **<Feature name>** — <description, unchanged> *(Depends on: …)* *(Priority: …)* *(Plan: [<feature-plan filename>](<path>) — implemented 2026-08-22)*
```

In `plan-only` mode the tail reads `— planned 2026-08-22` and the box stays empty.

If clean-check fails the feature — a Dependency Rule violation, a red verification, a plan that contradicts an earlier one — do not register it. Missing tests in a `tests: no` run are not a failure and must never be reported as one. Fix it (back through Phase 2 if the plan is wrong, Phase 3 if the code is), then re-check. Registration asserts, in both source documents, that the step was verified — so never register an unverified feature.

### Phase 5 — checkpoint

Print the feature's report:

```markdown
## <timestamp> — Feature: <name> (<priority>)

- **What it does:** <one or two sentences, from the feature plan>
- **Implementation plan:** <path>
- **Key decisions:** <what the plan decided that the breakdown didn't dictate>
- **Built:** <what exists now, or "plan only — no code">
- **Verified:** <clean-check result — build/tests (or "tests: not requested")/Dependency Rule>
- **Registered in:** <breakdown path>, <development plan path>
- **Next:** <the next feature, and why it's next>
```

Then, depending on `pacing`:

- `per-feature` — present the report and ask whether to go on to the next feature. The feature's shape was already argued through at Align, so this is a closing confirmation, not a second interview — but Align ran before the plan existed, so call out what the plan decided on its own, and state explicitly where the plan or the code diverges from what the user signed off on, rather than letting the report imply agreement. Do not start the next feature before the user replies.
- `end-only` — do not stop and do not ask. Present the report as information and continue straight into the next feature. The user can interrupt at any time; say so once, at the first feature, not after every one.

The two per-feature stops do different jobs: **Align settles the feature's shape before it is planned; the checkpoint closes out the plan and whatever was built from it.** In `plan-only` mode the checkpoint is the only place the user ever sees the plan — so run Align in full, and let the checkpoint report the plan's key decisions rather than shrinking to a path.

Two things interrupt the run regardless of pacing: a contradiction between feature plans (Phase 2), and a correction that invalidates something the user already confirmed. `end-only` means "don't stop for routine progress", not "don't stop when the agreed shape changed".

**Parallelism.** features that depend on nothing in flight may run through Phases 2 and 3 in parallel subagents — Phase 4 runs inline, one feature at a time, after the builds it registers have returned — but only in `end-only` pacing (`per-feature` is serial by definition), and never before the first feature has completed, since the first plan is what the others inherit their conventions from. Never parallelize across a dependency edge.

## Step 2 — the master implementation document

When the Traversing is done, write `<work-name>-implementation-<YYYYMMDD>.md` next to the source documents. It is deliberately simple: an index, not another plan. Its job is that six months from now, someone can start from one file and reach everything else.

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

## Step 3 — understanding review

If `understanding-review` was not pre-answered, ask it now, and log the question and answer either way: does the user want to be walked through the features one by one, or to accept them all? This review checks understanding, not implementation — what each feature is for, not whether its code works.

**No** — go to *Delivering*.

**Yes** — for each feature, in priority order: say what you understand it to do, what lies in and out of its scope, and what its plan assumed. Ask whether that matches. Where it does not, correct that feature's plan and any earlier plan it touches, log which built features are affected, tell the user what needs rebuilding, and carry on to the next feature.

## Architecture discipline while coding

Applies whenever clean-feature is building (`plan-and-implement` mode).

The Dependency Rule is checked at write time, not review time: an import from an outer layer inside domain or application code is a bug even when everything builds and passes. Business invariants belong on entities, orchestration in use cases, translation in adapters — exactly where the feature's plan placed them. A feature's plan is also bound by what already exists: reuse the ports and entities earlier plans defined instead of adding parallel ones, and when reuse does not fit, change the earlier plan at Phase 2 rather than work around it.

## Delivering

Done means: every in-scope feature has an implementation plan; in implement mode, the project's verification green — the build, plus the test suite in a `tests: yes` run; both source documents annotated to point at those plans; and the master implementation document written.

Close with a short summary for the user — features planned and implemented, features skipped and why, decisions made during the run and which of them the user was consulted on, contradictions between plans and how they were resolved, and anything deferred with its reason. Name the master implementation document last, as the place to start from next time.

That's it. Do not decompose requirements, re-prioritize them, or invent architecture of your own — this skill's job is to orchestrate the run and leave behind the plans, the code, the annotated source documents, and the master implementation document that ties them together.