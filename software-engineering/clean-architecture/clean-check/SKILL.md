---
name: clean-check
description: Verify which features are genuinely implemented and register them by marking checkboxes across every Clean Architecture implementation document — features breakdown, development plan, master implementation document, and feature implementation plans. Marking a box is the only edit it ever makes, and it never unchecks. Use whenever a feature has just been implemented and the documents need to catch up, whenever the user asks to mark, check, tick, update progress, or reconcile a breakdown / development plan / implementation plan, and whenever an orchestrator skill (e.g. clean-start) hands over a registration brief after the implementation.
---

# Clean Check — Verify, then Register

**Registrar** of the Clean Architecture implementation documents family. Plans come from clean-architecture, codes from clean-feature, multi-feature iterations from clean-start. This skill does two things and nothing else:

1. **Verify** — prove against the codebase that a feature is implemented
2. **Register** — mark the boxes that say so, in every related document

## Single clean-check edit permission

```
- [ ] **Cancel a booking**  →  - [x] **Cancel a booking**
```

Two characters. Every other line stays byte-for-byte identical.
Never uncheck. If the code contradicts a box that is already marked, leave it and report the contradiction.

## clean-check skill execution mode

Subagent-style: no questions mid-run, no negotiating. Anything that cannot be settled from the documents and the code — an unmatchable checkbox, a half-built slice, evidence against an existing tick — is left unedited and goes into the Step 6 report.

## Step 1 — assemble the inputs

1. **The documents.** Usually handed over with paths — use exactly those. Otherwis find them by conventional name (`*-scope-*.md`, `*-prioritization-*.md`, `clean-architecture-*.md`) and report what you resolved to. If a pattern matches more than one candidate, edit nothing and report it as a blocker.
2. **The codebase root.** If there is no codebase to check against, stop and report that as a blocker rather than registering on someone's say-so.
3. **The scope** — which feature(s) this run is registering. Default to every feature the documents mention; an orchestrator's brief usually names one.

Snapshot the documents so Step 5 can prove what changed. The script lives in this skill's `scripts/` directory — call it by full path from wherever the documents are:

```bash
python <skill-dir>/scripts/check_edits.py snapshot <doc1.md> <doc2.md> ...
```

## Step 2 — build the register

Inventory **every** checkbox item in every document — file, line number, exact line text — then match each to a feature identity. The same feature under different headings in different documents is one fact.

Read [references/document-map.md](references/document-map.md) before inventorying: the shape of each document type, where its checkboxes live, which items deliberately carry none, and how to match a feature across all four.

A near-miss is not a match — "Cancel a booking" vs "Cancel a booking with refund" are different work.

## Step 3 — verify against the codebase

Registering a feature that isn't really finished is worse than leaving it unregistered: every downstream decision reads these boxes as fact, and a false tick is invisible until something breaks.

The evidence bar, per layer and for the slice as a whole, is in [references/done-bar.md](references/done-bar.md). In short: the artifacts the plan names exist in the layers it puts them in, the slice is wired end to end, every outcome in the use case's result type is mapped and tested, and the project's verification is green.

A feature-level box is binary. Partial is not a fraction of done — half a slice leaves the feature box unticked, with what's missing named in the report.

## Step 4 — tick

Match the **full line** when editing, not the feature name alone.

- **Tick every instance of a fact, or none.** If a feature is finished, its box in the breakdown, the development plan, and the master implementation document all get ticked in the same run.
- **Step-level items are ticked on their own evidence.** Inside a feature implementation plan, an implementation-order step or a named test is done when *that* artifact exists and passes — so a plan can end this run with some steps ticked while its feature stays unticked elsewhere.
- **Already-checked stays checked.** Skip it.

## Step 5 — prove the edit was only checkboxes

```bash
python <skill-dir>/scripts/check_edits.py verify
```

The script compares every snapshotted file against its current state and passes only if each differing line is an unchecked-to-checked flip and nothing else. It fails on reworded lines, added or removed lines, and on unchecking.

On violation: revert that change before delivering and say so in the report. A failed verify is never something to explain away in prose.

## Step 6 — report

End with exactly this shape — nothing after it but, at most, a sentence pointing at it:

```markdown
## Registration report: <feature name, or the run's scope>

- **Documents updated:** <path — N boxes ticked; one line per document, "read, nothing to tick" when none>
- **Registered as finished:** <feature name — the evidence in one line — "None" if none>
- **Verified not finished:** <feature name — what is missing — box left unticked — "None" if none>
- **Step-level items ticked:** <plan path + step, one line each — "None" if none>
- **Unmatched checkboxes:** <document + item text + why it could not be matched — "None" if none>
- **Contradictions:** <already-ticked box the code does not support, or code that differs from its plan — "None" if none>
- **Documents missing from the run:** <a document type expected but not provided — "None" if none>
- **Blockers:** <no codebase, verification unrunnable, red build — "None" if none>
```

Write "None" rather than omitting a line.
