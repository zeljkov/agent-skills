---
name: scope-to-priority
description: Prioritize an existing features breakdown or feature list and then save it as a development plan in markdown document. Defaults to MoSCoW; also supports P-tiers, RICE, Kano, value-vs-effort, and a simple ranked order. When the breakdown already carries prioritization inherited from the requirement, that method and those labels are kept, then reviewed and completed rather than replaced. Use this whenever the user wants features, backlog items, or breakdown items prioritized, ranked, ordered by importance, scored, triaged, or sorted into "what to build first", or wants a development plan made from an existing feature list — whether the list is in a provided file or given in the conversation. Also use when the user asks to re-prioritize with a different method. Do NOT use it to breakdown a requirement into features or to implement anything.
---

# Prioritize Features

Load a features breakdown or a list of features and assign each one a priority using a named method, then save a **development plan** as a separate markdown document. The original features breakdown or feature list is never modified.

Work as a **product owner / organizer, not a technician**. You decide the order of value, not how things are built. Never add technologies, estimates in hours, architecture, or implementation steps.

## Inputs

1. **The features breakdown.** A features breakdown or feature list provided by the user: a markdown file, or a list given directly in the conversation. Read the whole content. It is expected to contain, at minimum, named features with short descriptions; it may additionally contain area groupings, dependency notes ("Depends on: …"), an Assumptions section, an Out-of-scope section, and **prioritization it already carries** (a Prioritization section, per-feature labels, tiers, ranks, or scores — typically inherited from the original requirement). Use whatever is present; if dependencies or scope fences are absent, treat the features as independent and note that in your assumptions. If the input is not recognizably a list of features (e.g., it is a raw requirement), tell the user it first needs to be broken down into features and stop.

2. **The method.** Choose it in this order, stopping at the first that applies:

   1. **The user named a method** — use it. If the breakdown already carries a different scheme, don't switch silently: say in one short message what it already uses and confirm they want it converted. On conversion, the existing labels become an input you weigh, not a rule you follow, and the conversion goes in Assumptions.
   2. **The breakdown already carries prioritization** — keep it, reading the reference for whichever method it resembles and keeping its own labels: (e.g. a P0 stays a P0). Do not fall back to the default and do not ask which method to use. Review and complete those priorities rather than redoing them (see "Audit inherited priorities: review, don't redo" section).
   3. **Neither** — use MoSCoW and do not ask.

   Supported methods and when each fits:


| Method | Use when | Reference |
| --- | --- | --- |
| **MoSCoW** (default) | General-purpose; scope fencing for a delivery | `references/moscow.md` |
| **P-tiers** | Product/tech-team triage by urgency; the breakdown already uses P0/P1/… labels | `references/p-tiers.md` |
| **RICE** | Comparing many candidates with numeric scores; user can give reach/impact/confidence/effort inputs | `references/rice.md` |
| **Kano** | Question is customer satisfaction, not delivery order | `references/kano.md` |
| **Value vs. effort** | Small scope; quick 2×2 triage | `references/value-effort.md` |
| **Ranked order** | User just wants a numbered "do this first" list | `references/ranked.md` |

Read only the reference file for the chosen method. It defines the categories or scoring, the discipline check, and the exact output layout.

If the user names a method not in this table, ask whether one of these is close enough or whether they want it added; do not improvise a method silently.

## Process

### 1. Breakdown understanding

From the features breakdown or the feature list, identify the **core value** (the feature(s) without which the whole effort is pointless), the **constraints** (deadlines, exclusions), the **dependency graph**, and any **prioritization already recorded** — including which features it covers, which it leaves unclassified, the meaning it gives each of its own labels, and any notes left for this step. These drive every method.

Dependencies are not only the `Depends on:` lines. A feature whose description promises something another feature delivers — a review, an approval, a notification, data drawn from elsewhere — depends on it just as hard. Read every description before assigning any priority, and record what you find on that feature's line in the plan, marked as undeclared in the breakdown.

A dependency that only part of a feature needs is still a dependency: the feature as written cannot be delivered at its level without the prerequisite.

### 2. Apply the method

Follow the chosen reference file. Rules that apply to all methods:

- **Every feature gets exactly one priority** — category, score, or rank.
- **Dependencies constrain priority**: a feature can never rank below a feature that depends on it. If B depends on A, A is in the same or a higher category / has the same or better rank than B.
- **Out-of-scope items** from the source breakdown stay out of scope; carry them into the development plan under the method's equivalent of "excluded" (e.g., MoSCoW "Won't have") so the fence is preserved.
- **Run the method's discipline check** (each reference has one, e.g., "not much more than 60% Must"). It tests *your* rating discipline, so it applies to the priorities you assigned. If it fails, revisit before presenting. Where the top category is an inherited definition of release scope rather than a rating — "P0 = required for the Phase 1 launch" — its size is the author's scope decision and the check does not apply to it; state the distribution in Assumptions and move on.
- Where a method needs inputs you cannot reasonably estimate as an organizer (RICE effort, Kano survey data), make a stated assumption and flag it — or ask the user once, in a single compact message, for just those inputs.

### 3. Audit inherited priorities: review, don't redo

Start from the inherited priorities and treat them as correct. "Reviewed, unchanged" is the expected outcome for most features; a change is an exception you can justify by one of the rules below. Work through them in this order:

1. **Fill the gaps.** Features marked unclassified, or simply never mentioned by the source scheme, get a priority now, using the method's rules. Mark each as newly assigned rather than inherited.
2. **Enforce dependencies.** Where a feature outranks something it depends on, fix it by **promoting the prerequisite** — that preserves the author's intent about the dependent feature. Demote the dependent only where promoting the prerequisite would contradict the source itself, and say so. Skip the promotion only where the source explicitly addresses this tension and settles it — a label alone is not evidence of deliberateness; then flag it to the user rather than overriding, and list it under **Unresolved dependencies**. Never leave a violation unmentioned.
3. **Protect the core value.** If a core-value feature sits below the top category, raise it and record why. If the source clearly put it there deliberately, flag it to the user instead of overriding quietly.
4. **Run the discipline check on what you assigned.** If your own assignments skew the distribution, adjust them. An inherited distribution that fails the check is not yours to fix: where the top category is a defined release scope, record its size in Assumptions and leave it; otherwise flag it to the user. Never rebalance wholesale, and never demote an inherited priority to hit a ratio.
5. **Settle the notes.** Resolve anything the source breakdown flagged for this step.

Beyond these, leave inherited priorities alone — including ones you would have rated differently. Record every departure from the source with its old value, new value, and reason; a silent overwrite defeats the point of carrying the priorities forward at all.

### 4. Review with the user

Before writing the file, present the result compactly (feature names under their priority) and ask one question: do these priorities match their intent? Where the breakdown arrived prioritized, mark each entry as inherited, newly assigned, or changed, and lead with the changes so they are the first thing the user sees. List any unresolved dependency as a decision the user has to make. Iterate until approved. Skip the review if the user asked for the file directly or is not available.

### 5. Write the development plan

Save next to the source breakdown as `<source-name>-prioritization-<YYYYMMDD>.md`, where `<source-name>` is the source file name without its extension (e.g., `customer-portal-scope-20260626.md` → `customer-portal-prioritization-20260626.md`). If the list came from the conversation, choose a short kebab-case name (e.g., `customer-portal-prioritization-20260626.md`). If the user runs a second method on the same breakdown, name it `<source-name>-prioritization-<method>-<YYYYMMDD>.md` so files don't overwrite each other. Never modify the source file.

Every development plan starts with this header, then continues with the method-specific layout from the reference:

```markdown
# Development Plan: <short name of the work>

Prioritized from `<source file name, or "the feature list given in conversation">` using **<Method>**. <One sentence on what the method's output means, e.g., "Implement in MoSCoW order; within a category, respect dependencies.">

## Assumptions

- Any assumption made while prioritizing (omit if none).
```

When the breakdown arrived already prioritized, say so in that first sentence — that the scheme came with the breakdown and was reviewed and completed here, not replaced — and add this section immediately after Assumptions:

```markdown
## Changes from the breakdown's prioritization

| Feature | Past | Present | Reason |
| --- | --- | --- | --- |
| <name> | <inherited label, or "unclassified"> | <label> | <the rule that required it> |

Everything not listed keeps the priority it arrived with.
```

If nothing changed, keep the section and replace the table with one line saying the inherited priorities were reviewed and left as they are.

If a dependency violation was left standing, add an **Unresolved dependencies** section — after the changes when there is one, otherwise straight after Assumptions, whether or not the breakdown arrived prioritized: one line per violation naming the dependent, the prerequisite, both levels, and why the source's placement was not overridden. Omit the section when there is nothing in it.

Rules for the file:

- Features keep their **exact names and descriptions** from the source breakdown; only priority information and dependencies are added.
- Inherited priorities keep their **exact labels** — no translation into another method's vocabulary. Where the source defines a level itself, its wording replaces the reference's section caption **and the action line beneath it**, which is dropped rather than kept alongside; otherwise both stand as the reference has them.
- Checklist items (`- [ ]`) remain checklist items; excluded items have no checkbox.
- Within a category, list features in dependency order.
- No technologies, estimates, or implementation detail.

### 6. Close

After presenting the file, mention in one short sentence that it can be redone with another method (name the alternatives) — and, if the method was inherited from the breakdown, that doing so would replace the requirement author's own scheme. Do not ask a question.

That's it. Do not split requirements, implement, or create tickets — this skill's only output is the development plan file.
