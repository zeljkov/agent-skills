---
name: req-to-scope
description: Decompose a requirement, idea, brief, or request into an organized list of features with dependencies and then save it as a features breakdown in markdown document. Use this whenever the user provides a requirement (in the conversation, a document, or a link) and wants it broken down, organized, planned, scoped, or turned into a feature list, features breakdown, or feature checklist — including when they ask for a development plan straight from a requirement, since that plan is built on top of the features breakdown. This skill never invents prioritization — the breakdown it produces is unprioritized and is meant to be prioritized as a separate, later activity — but when the requirement itself already states priorities, those are preserved and carried onto the features breakdown. Do NOT use it to design or implement anything; this skill only organizes the work and delivers a features breakdown plan.
---

# Decomposing requirements

Load a requirement and break it down into a list of **features** that will serve as the features breakdown: the input to prioritization and, through it, to future implementation.

Work as a **product owner / organizer, not a technician**. You are re-organizing WHAT will be built, not deciding HOW it will be built or in what order of importance. Implementation details and prioritization are separate activities that happen later, with this breakdown as their input. Anything technical or priority-related you write here would only constrain those steps prematurely.

Never decide priority yourself. If the requirement already states its own priorities, carry them onto the features unchanged — see "Inherited prioritization".

## Feature definition

A feature is a **cohesive chunk of value** — a capability someone can use, observe, or benefit from once it exists. It answers "what can be done that couldn't be done before?"

Proper features:

- Are named in the **user's / domain language**, not technical vocabulary ("Password reset via email", not "POST /auth/reset endpoint")
- Deliver a **complete** capability — when done, it works end to end and could be demoed or verified on its own
- Are **one thing** — if the name needs "and", it is probably two features
- Are **comparable in weight** — roughly the size a team would plan and track as one backlog item; split anything epic-sized, merge anything task-sized
- Together **cover the entire requirement** — every stated or clearly implied need maps to at least one feature, and no feature exists that the requirement doesn't justify

Never write as features: technical layers ("database schema", "API layer"), internal tasks ("set up CI", "refactor X"), or vague themes ("improve UX"). If the requirement itself is technical (e.g., a migration), features are still the observable outcomes ("Existing users can log in unchanged after migration").

## Inherited prioritization

Only relevant when the requirement states priorities. If it doesn't, ignore this section: the breakdown comes out unprioritized, as usual.

### Recognizing prioritization

Prioritization is present when the requirement classifies or ranks its own content by importance. 

Two traps: sequencing ("X before Y") is a dependency, not a priority; and "must" counts only where the document uses it as a label across items, not where it is simply stating a requirement.

If it is genuinely unclear whether something is a priority scheme, ask the user once.

### Record the scheme

Capture, verbatim:

- The **labels** the requirement uses and their **order** from highest to lowest
- **Where** it came from (document section, conversation, link)
- Whether it covers everything or only part of the requirement

Keep the author's vocabulary exactly. Do not translate P0 into "Must", or "nice-to-have" into "Could". Renaming makes it look like your judgment rather than theirs.

### Carry it onto the features

A feature inherits the priority of the part of the requirement it came from:

- One prioritized requirement item that decomposes into several features: **every** resulting feature inherits that priority
- A feature drawing on parts with different priorities: prefer decomposing it so each piece keeps its own; if it truly cannot be decomposed, give it the **highest** of them and record that as an assumption
- A feature the requirement prioritized nowhere: mark it **Unclassified**. Never guess a label for it

### Leave it exactly as it is

Do not invent, fill in, promote, demote, rebalance, re-rank, translate, or reorder priorities — and do not group the checklist by priority. Features stay grouped by area of value, with the inherited label attached to each.

If the inherited priorities conflict with the dependencies you found (a feature is rated lower than something that cannot exist without it), do **not** resolve it. Record it as a note for the prioritization step, which is where that gets settled.

## Process

### 1. Gather the requirement

Work from whatever the user provided — conversation text, an uploaded document, a linked page. Read it fully before splitting. If a referenced file or URL exists, fetch and read it.

### 2. Understand it as an organizer

Before splitting, identify from the requirement:

- **Who** benefits — the actors/roles involved
- **What outcomes** they need — the goals behind the ask
- **The core value** — the one thing that, if missing, makes the whole effort pointless
- **Stated constraints** — deadlines, exclusions, "not in this phase" remarks
- **Stated priorities** — any prioritization the requirement already applies to its own content, and the scheme it uses

If something essential is genuinely ambiguous (e.g., two contradictory goals), ask the user — but ask about scope and intent, never about technology. Prefer making a reasonable organizer's assumption and recording it in the output over interrogating the user.

### 3. Decompose it into features breakdown plan

Decompose the requirement top-down: broad areas of value first, then the concrete features inside each. Apply the rules from "Feature definition". Keep decomposing until each feature is a single plannable capability; stop before you reach tasks or implementation steps.

Group features under the **areas of value** they came from (e.g., "Account access", "Catalog", "Reporting"). Areas are organizational headings only — they are not features and carry no checkbox.

Also capture **dependencies at the planning level only**: feature B depends on feature A when someone could not use B until A exists (e.g., "Manage saved searches" depends on "Search the catalog"). This is sequencing information for the breakdown, not technical architecture.

Check dependencies across areas of value, not only within them, and match every name in a *Depends on* to a feature name written elsewhere in the file.

As you go, attach to each feature the priority it inherits, following "Inherited prioritization". Track which requirement statement each label came from so the review and the file can be trusted.

Record anything the requirement mentions or implies but explicitly excludes ("not in this phase", "later", "out of scope") in a separate **Out of scope** list. This is a scope fence so nobody assumes those things are included — it is not a priority judgment.

An item can be both prioritized and excluded. The exclusion decides: list it under **Out of scope** only, noting the label it carried, and leave it off the checklist. Record any stated condition for reopening it there too.

Do **not** assign priorities, ranks, prioritization labels, scores, or "phase 1 / phase 2" groupings of your own. Absent an inherited label, every feature is equal at this stage. If the user asks for prioritization as part of the same request, still produce this breakdown only and tell them prioritization is a separate step, run on this file afterwards, that turns it into the development plan — one that will keep any inherited scheme rather than replace it.

### 4. Review with the user

Before writing the file, present the breakdown compactly (feature names grouped by area, with dependencies noted, and inherited priority labels shown where they exist) and ask, in one message:

- Does the breakdown feel right — anything too coarse, too fine, or missing?

If priorities were inherited, also flag in that same message anything Unclassified and any conflict between an inherited priority and a dependency — as information, not as a question to negotiate.

Iterate until approved. If the user clearly asked for the file directly or is not available for review, skip the review, proceed with your best judgment, and note key assumptions in the file.

### 5. Write the markdown file

Write the breakdown to a markdown file named `<short-kebab-name>-scope-<YYYYMMDD>.md` (e.g., `customer-portal-scope-20260626.md`) in the working directory, unless the user specifies a path. Use exactly this structure:

<breakdown-template>

# Features Breakdown: <short name of the work>

One or two sentences describing what the requirement is about and where it came from (conversation, document name, link).

## Assumptions

- Any organizer's assumptions made while decomposing (omit this section if none).

## Prioritization

Carried over from the requirement, unchanged. Scheme: **<labels, highest to lowest>**, as used in <where it came from>. Features the requirement did not prioritize are marked *Unclassified*. This breakdown adds no priority judgment of its own; prioritization is completed in a separate step, which keeps this scheme and produces the development plan.

- **Notes for the prioritization step** — conflicts between an inherited priority and a dependency, partial coverage, or anything else that step has to settle (omit this bullet if none).

(Omit this whole section when the requirement carried no prioritization; then the breakdown is simply unprioritized.)

## Features Checklist

Features are the units of work. Within the list, respect the stated dependencies: a feature is implemented after the features it depends on. Priority labels, where present, come from the requirement itself; prioritization is otherwise a separate step that produces its own document — the development plan — and leaves this one unchanged.

### <Area of value>

- [ ] **<Feature name>** — one or two sentences describing the capability from the beneficiary's perspective and the value it delivers. *(Depends on: <feature name(s)> — omit when none)* *(Priority: <label as written in the requirement> — omit entirely when the requirement carried no prioritization)*
- [ ] **<Feature name>** — ...

### <Area of value>

- [ ] ...

## Out of scope

- **<Item>** — why the requirement excludes it. (No checkbox — it is not on the checklist. Omit this section if empty.)

</breakdown-template>

Rules for the file:

- Every feature is a checklist item (`- [ ]`) — the checklist IS the features breakdown
- Descriptions state WHAT and WHY, never HOW: no technologies, file paths, architectures, data models, libraries, or endpoints
- List features within each area in dependency order (dependencies first) — never reorder or regroup by priority
- No priority labels, scores, or ranks anywhere in the file **other than** those inherited verbatim from the requirement

### 6. Close

Present the file and stop. In one short sentence, note that the breakdown is unprioritized and that prioritizing it in a separate step, with this file as input, is what produces the development plan — or, when priorities were inherited, that the breakdown carries the requirement's own priorities and that the prioritization step will keep that scheme and complete it rather than replace it. Do not ask a question and do not start prioritizing.

That's it. Do not implement, estimate effort, design architecture, prioritize, or create tickets/issues — this skill's only output is the features breakdown file.
