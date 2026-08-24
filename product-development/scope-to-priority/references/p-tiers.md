# P-tiers (P0–P4)

## The P0 to P4 System (Applied in Product/ Tech Teams)

Being the favourite of product managers and even dev teams, the P-level system (such as in Fibery and ClickUp) provides transparency and flexibility. Every rank is not easy:

| Level | Meaning | Action |
|---|---|---|
| P0 | Blocker / Critical Failure | Immediate attention required. Drop everything. |
| P1 | High levels of priority / Must Fix | Address after P0. Still urgent, but not a blocker. |
| P2 | Medium levels of priority / Should Fix | Work on it soon. Doesn't break the system. |
| P3 | Low levels of priority / Nice to Have | Tackle if time allows. Often gets backlogged. |
| P4 | Minimal or Experimental | Can be postponed or archived. Might never be done. |

Assign every feature exactly one level. The core value lives in P0. Put the source breakdown's Out-of-scope items in the Out of scope section, not in P4 — P4 is "might never be done", not "excluded".

Labels are the bare tier names (`P0`, `P1`, …). When a breakdown arrives already carrying P-levels, keep those labels exactly as written; do not translate them into Must/Should or any other vocabulary.

## Discipline check

- **P0 is the blocker set, and it is small.** If a large share of the list is P0, the levels were used as emphasis rather than priority — re-examine. Test each P0: without it, does the delivery fail outright?
- **P1 carries the weight.** Most of what actually ships this time should sit in P0–P1; if P0 and P1 are near-empty while P2 is crowded, the plan has no committed core.
- **P3 is the contingency** that gets dropped when time runs out. A P3 tier that is empty means there is no slack to cut.
- A dependency target must sit at the same or a lower number than everything depending on it (P0 is highest). If it does not, promote the prerequisite and note the adjustment.

## Output layout (after the common header)

```markdown
## Development Checklist

Implement in level order, P0 first; within a level, respect the listed dependencies.

### P0 — Blocker / Critical Failure

*Immediate attention required. Drop everything.*

- [ ] **<Feature name>** — <description from source>. *(Depends on: … — omit when none)*

### P1 — High levels of priority / Must Fix

*Address after P0. Still urgent, but not a blocker.*

- [ ] ...

### P2 — Medium levels of priority / Should Fix

*Work on it soon. Doesn't break the system.*

- [ ] ...

### P3 — Low levels of priority / Nice to Have

*Tackle if time allows. Often gets backlogged.*

- [ ] ...

### P4 — Minimal or Experimental (not planned)

*Can be postponed or archived. Might never be done.*

- **<Feature name>** — why it sits this low.

## Out of scope

- **<Item>** — reason.
```

Omit empty levels except P0, which must never be empty.
