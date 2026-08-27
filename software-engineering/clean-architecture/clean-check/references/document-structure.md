# document-structure — checkboxes explanation

Four document types can arrive in a run, in any combination. 
Each carries checkboxes at a different granularity, and each has items that deliberately carry **none** — adding a box to one of those is an edit, not a registration.

## 1. Features breakdown (from `req-to-scope` skill)

Named `<short-name>-scope-<YYYYMMDD>.md`. The canonical source of feature **names** — every other document copies them from here.

```markdown
## Features Checklist

### <Area of value>

- [ ] **<Feature name>** — description. *(Depends on: <feature>)* *(Priority: <label>)*
```

- Checkboxes: one per feature, under `## Features Checklist`, grouped by `### <Area of value>`.
- **No checkbox, ever:** area headings, the `## Assumptions` bullets, the `## Prioritization` notes, and everything under `## Out of scope` — those are scope fences, not work.
- The trailing `*(Depends on: …)*` and `*(Priority: …)*` italics are part of the line: leave them untouched when flipping the box.

## 2. Development plan (from `scope-to-priority` skill)

Named `<short-name>-prioritization-<YYYYMMDD>.md`. Contains the same features as the breakdown, regrouped by priority. Names and descriptions are copied **verbatim**, which makes matching between these two exact rather than fuzzy.

```markdown
## Development Checklist

### Must have

- [ ] **<Feature name>** — <description>. *(Depends on: …)*
```

- The grouping depends on the method used: MoSCoW (`### Must have` / `Should have` / `Could have`), P-tiers (`### P0` …), or a single numbered list for ranked order — `- [ ] **1. <Feature name>** — …`, where the number is part of the line, not a separate item.
- **No checkbox, ever:** `### Won't have (this time)` entries and any `## Out of scope` section — deliberately excluded work. RICE and value-vs-effort layouts may present features in a table; a table row is not a checklist item and gets no box added to it.

## 3. Master implementation document (from `clean-start` skill)

The orchestrator's run record: the features in build order with pointers to each one's implementation plan, plus the run's phases. Its exact shape belongs to clean-start and may vary between runs, so treat it **structurally rather than by template**: any `- [ ]` line that names a feature is the same fact as that feature's box in the breakdown and the development plan, and any `- [ ]` line naming a run phase or step is its own fact, verified on its own evidence.

Match here by the **plan path** it points at first, and by feature name second — a orchestrator's record often abbreviates names in a way the breakdown does not.

## 4. Feature implementation plan (from `clean-architecture` skill)

Named `plans/clean-architecture-<kebab-case-topic>.md`. One vertical slice, traced through the layers. Its sections are numbered: §1 feature summary, §2 context, §4 domain, §5 application, §6 interface adapters, §7 tests, §8 implementation order.

Checkboxes here come at two granularities, and confusing them is the easiest way to mis-register a run:

- **§1 is feature-level.** The summary quotes the feature's breakdown entry verbatim — including its box, when it has one. That box is the *same fact* as the breakdown's and the development plan's, and is ticked with them or not at all. The verbatim quote is also how a plan is matched back to the feature it implements.
- **§7 and §8 are step-level.** Named tests and ordered build steps are each their own fact, ticked on their own evidence. §7 may legitimately be a single "None — tests not requested" line carrying no box at all — that is a complete section, not a gap. Every §8 step being ticked is evidence toward the feature, not the same claim as the feature — a plan whose steps are all ticked still needs the full done bar met before §1 and the breakdown follow.

## Matching a feature across documents

1. The **breakdown name** is the identity. The development plan copies it exactly; match on the full name string.
2. The **plan** matches through its §1 verbatim entry; the filename's kebab-case topic is corroboration, not proof — two features can produce similar filenames.
3. The **master document** matches by plan path, then by name.
4. **A near-miss is not a match.** Differing by a word, a tense, or an "and" may mean genuinely different scope ("Cancel a booking" vs "Cancel a booking with refund"). Leave it, report it as unmatched — a wrong tick is unrecoverable in a way an unticked box is not, because nobody re-verifies a box that already claims to be done.
5. A feature that appears in the breakdown but in **no** other document is not an error to fix here; register it where it does appear and note the absence in the report.
