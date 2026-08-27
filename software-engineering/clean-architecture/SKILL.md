---
name: clean-architecture
description: Produce a Clean Architecture implementation plan as a markdown document — either a general plan for an entire or partial requirement (layer-by-layer, phased) or a feature plan tracing one feature as a vertical slice through every layer. Use whenever the user asks how to implement, structure, plan, design, or approach a requirement, feature, epic, user story, or system under Clean Architecture (or layered/onion/hexagonal architecture), even if they don't say the word "plan" — e.g. "break down this requirement". Also use whenever this skill is invoked as a planning subagent by a orchestrator skill (e.g. clean-start) that hands over a feature brief — a verbatim feature entry with priority, source documents, an alignment record, earlier feature plans, and a run mode.
argument-hint: <requirement or feature description, e.g. "a booking system for a gym" or "cancel a booking with a refund" — or a orchestrator's feature brief>
---

# Clean Architecture Plan

Turn a requirement into an implementation plan that respects Clean Architecture: the four layers, the Dependency Rule (source-code dependencies point only inward), boundary crossing through inner-layer-owned interfaces, and DTOs across boundaries. The deliverable is always a **markdown plan document** — this skill plans, it does not write production code.

The skill runs in one of two operating modes, and everything else in this document applies to both unless a step says otherwise.

Ground rules for every plan live in [clean-feature/references/principles.md](clean-feature/references/principles.md). Read it first if you are not already applying its rules from memory in this conversation. For a compact orientation — the canonical directory layout, the boundary-crossing pattern, and the dependency direction at a glance — see [clean-feature/references/core-concept.md](clean-feature/references/core-concept.md); reach for it when you need the shape of a Clean Architecture project rather than the full rules.

## Step 0 — Determine the operating mode

- **Interactive** — a user invoked this skill directly with a requirement or feature description. Converse normally: ask when genuinely ambiguous, confirm choices, deliver conversationally.
- **Orchestrated** — a orchestrator (such as the clean-start skill) instantiated this skill as a subagent and passed a **feature brief** (described below). There is no user at the other end of this session — the orchestrator owns the conversation. Therefore: **never stop to ask a question mid-run.** Where interactive mode would ask, make the most defensible assumption, record it, and surface it in the return contract so the orchestrator can put it to the user. A subagent that blocks on a question it cannot deliver stalls the whole run; a subagent that guesses silently poisons every feature after it. Recording and returning is the only correct middle.

Detect the mode by the input's shape: a feature brief (verbatim feature entry + document paths + mode setting) means orchestrated; free-form prose from a person means interactive. If a direct user hands you a brief-shaped input, treat it as interactive — you can still ask them things.

## The orchestrator's feature brief (orchestrated mode)

The brief contains exactly these, and each one changes what you do:

1. **The feature's entry from the features breakdown, verbatim** — name, description, dependencies. This is the scope. Do not widen it, and do not re-decide project-level questions inside it.
2. **Its priority label from the development plan** — record it in the plan document (§1 of the feature template) so the plan is traceable to the development plan without opening it.
3. **Paths of the two source documents and the feature's alignment record within them** — the breakdown, the development plan, and what the user agreed during the orchestrator's Align phase. The alignment record is **required reading and binding**: it is the agreed shape of the feature. Build the plan on its answers; never re-decide something it settles. Where the record is silent, that is where your recorded assumptions live.
4. **Paths of every feature implementation plan already produced in this run**, with the conventions they established. Read them — they are this run's architecture (see Step 2, context 3).
5. **The run's `tests` setting** (`no` / `yes`) — whether the user asked for tests in this run. Absent from the brief means `no`. It decides §7 of the plan and nothing else: on `no`, §7 reads "None — tests not requested" and no other section mentions tests, deferred or otherwise.
6. **The run `mode`** (`plan-only` / `plan-and-implement`) — state in the plan document (§1) whether this plan is a document to be executed later or is about to be implemented immediately, because it changes how self-contained the plan must be: a `plan-only` plan is the feature's entire deliverable and must stand alone months later.

If a brief arrives with pieces missing (no alignment record, no prior-plan paths on a non-first feature), do not guess around the gap — note it and return it as a blocker in the return contract. The orchestrator promised "nothing else, and nothing less"; hold it to that.

## Step 1 — Pick the starting point

Two starting points produce two different plan shapes:

- **General** — the input is an entire or partial requirement: a product description, an epic, a module, a set of capabilities ("a gym booking system", "the invoicing part of our ERP"). The plan is organized **layer by layer**: what the Domain contains, what the Application orchestrates, which adapters and frameworks sit outside, and in what phases to build it. Template and guidance: [clean-feature/references/general-plan.md](clean-feature/references/general-plan.md).
- **Specific** — the input is a single feature or use case ("cancel a booking with a refund", "export monthly report as PDF"). The plan is a **vertical slice**: the one feature traced through every layer from entity to endpoint, with the artifacts and boundary crossings it needs — plus its tests, if the user asked for tests. Template and guidance: [clean-feature/references/feature-plan.md](clean-feature/references/feature-plan.md).

Decide by scope, not phrasing: if the input decomposes into several independent use cases, it's general; if it is one use case (one command or one query, possibly with a couple of variants), it's specific. In interactive mode, when genuinely ambiguous, ask the user which plan they want rather than guessing — the two documents look very different.

In **orchestrated mode the starting point is always Specific** — the orchestrator iterates features one at a time. If the briefed feature turns out to decompose into several independent use cases, do not silently switch to a general plan and do not plan all of them as one bloated slice: plan the smallest coherent slice that honors the alignment record, and return the decomposition finding as an open question so the orchestrator can take it back to the breakdown.

## Step 2 — Understand the context

Before writing anything, establish which of three contexts you are in — they are not exclusive; an orchestrated run in an existing repository is contexts 1 and 3 at once:

1. **Existing codebase** — explore it first: find the layer folders, naming conventions, error-handling style, and how boundaries are currently crossed. The plan must extend the project's existing dialect of Clean Architecture, not impose a new one. Note the conventions you found in the plan's "Context" section.
2. **Greenfield** — the target language/stack matters only if it changes the plan's shape. In interactive mode, ask (or infer from the conversation); in orchestrated mode, infer from the brief and the source documents, record the inference, and return it as an assumption. Keep the plan language-agnostic where possible; name concrete frameworks only in the Frameworks & Drivers layer, where they belong.
3. **Prior plans in this run** (orchestrated mode) — no code may exist yet, but the earlier feature implementation plans handed over in the brief have already fixed the stack, the layer layout, the naming, the ports, and the entities. **Those plans are this run's codebase.** Read every one before planning; reuse the ports and entities they define instead of inventing parallel ones; name in your plan's "Context" section which earlier plan you used as the reference example. The first feature through the loop has no priors — its plan *establishes* the conventions, so state them explicitly (they will be quoted in every later brief), and if the stack supports an architecture test or import linter, offer introducing it in the implementation order, so the Dependency Rule is enforced mechanically for every feature after this one — offer, not impose: it is the user's call, like tests.

Then **extract the raw material** from the requirement: candidate entities and their invariants, use cases (verb + noun), external systems (payment, email, storage…), and actors. These become the skeleton of the plan. In orchestrated mode the alignment record overrides inference — where it names a boundary, a failure behavior, or a scope edge, that is the answer.

**Contradiction discipline.** When the feature being planned genuinely needs something incompatible with an earlier plan — a port shaped differently, an entity split, a convention broken — never let the new plan quietly differ, and never work around the conflict with a parallel abstraction. Two plans describing incompatible architectures is the worst outcome this skill can produce, because everything downstream inherits the split. Plan the feature the way it should be, describe the conflict precisely (which earlier plan, which section, what must change there and why), and return it as a **contradiction** in the return contract. Resolving it — updating the earlier plan and whatever was built from it — is the orchestrator's decision, not yours.

## Step 3 — Write the plan

Read the reference for the chosen starting point and follow its template section by section. Work part by part, inside-out — Domain first, then Application, then adapters, then frameworks — because each outer layer can only be planned once the interfaces the inner layer owns are known.

**Tests go in the plan only if the user asked for them.** Clean Architecture mandates testability, not tests, and this skill follows it exactly — see the testing section of [clean-feature/references/principles.md](clean-feature/references/principles.md). In interactive mode, plan no tests unless the requirement or the conversation asked for them; if the existing codebase tests slices like this one, say so and let the user decide rather than deciding for them. In orchestrated mode, the brief's `tests` setting decides, and its absence means no. Either way the tests section then reads "None — tests not requested" and nothing anywhere else in the document calls that a gap, a risk, or a follow-up.

In orchestrated mode, additionally record in the document: the priority label and the run mode in §1 (Feature summary), and in §2 (Context) the earlier plans read, the conventions inherited from them, and — for the first feature — the conventions established.

Save the document as `plans/clean-architecture-<kebab-case-topic>.md` in the project root (create `plans/` if needed), unless the user or the orchestrator's brief names a different location. Tell the user — or the orchestrator, via the return contract — where it is.

## Step 4 — Self-check before delivering

Walk the finished plan against the checklist in [clean-feature/references/plan-checklist.md](clean-feature/references/plan-checklist.md). The most common failures to catch:

- A dependency arrow pointing outward (an entity that "uses the repository", a use case importing a framework type).
- Business rules placed in a controller, endpoint, or repository instead of the Domain or Application layer.
- Domain entities crossing a boundary where a DTO belongs.
- Abstraction for its own sake — a port or layer with exactly one conceivable implementation and no boundary to protect. Clean Architecture's own literature warns against ceremonial compliance; every interface in the plan must earn its place.
- Tests nobody asked for. Clean Architecture requires testability, not tests, so the plan carries tests only when the user requested them — see the testing section of principles.md — and never records their absence as a gap.

In orchestrated mode, add three checks:

- Every decision the alignment record settles appears in the plan **as settled** — not re-decided, not contradicted.
- Every port and entity the plan uses either comes from an earlier plan (named) or is new for a reason the plan states.
- Every assumption, open question, and contradiction found on the way appears in the return contract — nothing is resolved by silent guessing.

Fix what the checklist catches, then deliver.

## Step 5 — Deliver

**Interactive mode:** state where the plan file is and summarize its phases (general) or slice (specific) in a few sentences.

**Orchestrated mode:** end the run by returning a structured result — this is the contract the orchestrator consumes, so keep the exact shape:

```markdown
## Plan result: <feature name>

- **Plan document:** <path>
- **Starting point:** specific (vertical slice)
- **Mode noted in plan:** plan-only | plan-and-implement
- **Tests planned:** yes (§7 cases named) | no (not requested)
- **Conventions:** inherited from <earlier plan(s)> | established by this plan: <stack, layer layout, naming, in one line each>
- **Decisions made:** <what the plan decided that the brief and alignment record didn't dictate>
- **Assumptions recorded:** <each assumption and where the plan depends on it — "None" if none>
- **Contradictions found:** <earlier plan + section + required change + reason — "None" if none>
- **Open questions for the user:** <decision-shaped, with concrete options — "None" if none>
- **Blockers:** <missing brief pieces or anything preventing a sound plan — "None" if none>
```

Write "None" rather than omitting a line, so the orchestrator never has to wonder whether an empty category was empty or forgotten.
