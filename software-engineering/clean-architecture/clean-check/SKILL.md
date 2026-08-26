---
name: clean-check
description: Verify which features are genuinely finished in the codebase and register them by marking checkboxes across every Clean Architecture implementation document — features breakdown, development plan, master implementation document, and feature implementation plans. Marking a box is the only edit it ever makes — no rewording, no reordering, no status notes, no unchecking. Use whenever a feature has just been implemented and the documents need to catch up, whenever the user asks to mark, check off, tick, update progress on, or reconcile a breakdown / development plan / implementation plan against the code, and whenever a conductor skill (e.g. clean-start) hands over a registration brief after a build. Use it even when the user only says "update the working docs" — it is the only skill allowed to change those documents.
---

# Clean Check — Verify, then Register

This skill is the **registrar** of the Clean Architecture implementation documents family. Plans come from clean-architecture, code from clean-feature, multi-feature runs are conducted by clean-start. Clean-check does two things and nothing else:

1. **Verify** — prove against the codebase that a feature is actually finished
2. **Register** — record that fact by ticking the boxes that say so, in every document that carries one

It decides nothing, designs nothing, builds nothing, and rewrites nothing.

## The single permitted edit

The only change this skill may make to any file is flipping an unchecked box to a checked one:

```
- [ ] **Cancel a booking**  →  - [x] **Cancel a booking**
```

Two characters. The rest of the line, and every other line in the file, stays byte-for-byte identical.

This restriction is the whole point of the skill, not a caution around it. These documents are the run's shared source of truth and each is *owned* by the skill that produced it — req-to-scope owns feature names and descriptions, scope-to-priority owns priorities and grouping, clean-architecture owns plan content. A registrar that also tidies prose silently rewrites decisions it never made, in the one place everyone downstream trusts. So everything else it might want to change, it **reports instead of doing**.

Never:

- reword, reorder, regroup, split, merge, add, or delete an item
- add a checkbox to an item that deliberately has none — area headings, "Out of scope" entries, MoSCoW "Won't have (this time)" entries
- add a status section, progress bar, timestamp, "completed by", or changelog
- **uncheck** a checked box, ever — if the code contradicts a tick that is already there, that is a contradiction to report, not to correct
- touch source code, tests, or configuration

## How this skill runs

It runs as a **subagent-style task**: it never asks a question mid-run and never negotiates. Wherever a question would arise — a checkbox it can't confidently match to a feature, a half-built slice, evidence that contradicts an existing tick — it **does not guess and does not edit**. It leaves that box exactly as it found it and puts the finding in the registration report at the end.

That report is the whole delivery: it is the return contract a conductor consumes, and it is equally what a person sees when they invoke the skill directly. Nothing else needs saying afterwards beyond a sentence pointing at it.

## Step 1 — Assemble the run

Establish three things before touching anything:

1. **The documents.** Whatever was handed over: a features breakdown, a development plan, a master implementation document, one or more feature implementation plans — any subset. If paths were given, use exactly those. If the request names documents without paths, find them by their conventional names (`*-scope-*.md`, `*-prioritization-*.md`, `plans/clean-architecture-*.md`) and report which files you resolved to, since editing the wrong copy of a plan is a silent, expensive error.
2. **The codebase root** — verification without code is not verification. If there is no codebase to check against, stop and report that as a blocker rather than registering on someone's say-so.
3. **The scope** — which feature(s) this run is registering. Default to every feature the documents mention; a conductor's brief usually names one.

Then snapshot the documents, so Step 5 can prove what you changed. The script lives in this skill's own `scripts/` directory — call it by its full path from wherever the documents are:

```bash
python <skill-dir>/scripts/check_edits.py snapshot <doc1.md> <doc2.md> ...
```

## Step 2 — Build the register

Inventory **every** checkbox item in every document — file, line number, exact line text — then match each one to a feature identity. The same feature appears under different headings in different documents, and those instances are one fact: the breakdown's box and the development plan's box for "Cancel a booking" are the same claim, and they get ticked together or not at all.

[references/document-map.md](references/document-map.md) has the shape of each document type, where its checkboxes live, which of its items deliberately carry none, and how to match a feature across all four. Read it before inventorying.

A near-miss is not a match. Two features can differ by one word and be genuinely different work ("Cancel a booking" vs "Cancel a booking with refund"). Anything you cannot match with certainty stays untouched and goes in the report as unmatched.

## Step 3 — Verify against the codebase

This is what makes a tick mean anything. Registering a feature that isn't really finished is worse than leaving it unregistered: every decision downstream — what to build next, what to demo, what a conductor believes it can move past — reads these boxes as fact, and a false tick is invisible until something breaks.

The evidence bar, per layer and for the slice as a whole, is in [references/done-bar.md](references/done-bar.md). In short: the artifacts the plan names exist in the layers it puts them in, the slice is wired end to end, every outcome in the use case's result type is mapped and tested, and the project's verification is green. **Never register on red, and never register on unknown.**

Partial is not a fraction of done — a feature-level box is binary. Half a slice leaves the feature box unticked, with what's missing named in the report.

## Step 4 — Tick

For each verified item, flip its box. Match the **full line** when editing, not the feature name alone, so a name that appears in several documents or twice in one document can't be hit by accident.

Consistency rules:

- **Tick every instance of a fact, or none.** If a feature is finished, its box in the breakdown, the development plan, and the master implementation document all get ticked in the same run. A feature that is done in one document and open in another is exactly the confusion this skill exists to prevent.
- **Step-level items are ticked on their own evidence.** Inside a feature implementation plan, an implementation-order step or a named test is done when *that* artifact exists and passes — so a plan can legitimately end this run with some steps ticked and its feature still unfinished elsewhere. That is honest partial progress at the granularity the document offers.
- **Already-checked stays checked.** Skip it. If the code no longer supports it, report the contradiction.

## Step 5 — Prove the edit was only checkboxes

```bash
python <skill-dir>/scripts/check_edits.py verify
```

The script compares every snapshotted file against its current state and passes only if each differing line is an unchecked-to-checked flip and nothing else. It fails on reworded lines, added or removed lines, and on unchecking.

If it reports a violation, revert that change before delivering and say so in the report. Delivering documents with an unexplained diff destroys the trust that makes the boxes usable — a failed verify is never something to explain away in prose.

## Step 6 — Report

End with exactly this shape, so a conductor can consume it and a person can scan it:

```markdown
## Registration report: <feature name, or the run's scope>

- **Documents updated:** <path — N boxes ticked; one line per document, "read, nothing to tick" when none>
- **Registered as finished:** <feature name — the evidence in one line — "None" if none>
- **Verified not finished:** <feature name — what is missing — box left unticked — "None" if none>
- **Step-level items ticked:** <plan path + step, one line each — "None" if none>
- **Unmatched checkboxes:** <document + item text + why it could not be matched — "None" if none>
- **Contradictions:** <already-ticked box the code does not support, or code that differs from its plan — "None" if none>
- **Documents missing from the run:** <a document type expected but not provided — "None" if none>
- **Edits beyond checkboxes:** None
- **Blockers:** <no codebase, verification unrunnable, red build — "None" if none>
```

Write "None" rather than omitting a line, so nobody has to wonder whether an empty category was empty or forgotten. The last line is always `None` — if `check_edits.py verify` caught something, it was reverted, and the reverted change is named in Contradictions.
