# RICE

Score every feature on four factors and rank by score.

- **Reach** — how many people/events per period benefit (number; use relative scale 1–10 if absolute counts are unknown)
- **Impact** — effect per person: 3 = massive, 2 = high, 1 = medium, 0.5 = low, 0.25 = minimal
- **Confidence** — 100% high, 80% medium, 50% low. Below 50% is a guess; say so.
- **Effort** — relative size in person-weeks or a 1–10 relative scale. This is the only place effort appears, and it is a coarse relative size, not an estimate commitment.

**Score = (Reach × Impact × Confidence) ÷ Effort.**

Reach and Effort are the inputs an organizer is least able to guess. If the user has not supplied them, ask once in a compact message listing the features and asking for rough relative values, or state a clear assumption (e.g., "Reach estimated on a 1–10 scale from the actors named in the plan") and flag it in Assumptions.

## Discipline check

Sort by score, then verify no feature sits above a feature it depends on; if it does, move the dependency up to just above it and note the adjustment. Watch for scores clustered in a narrow band — that usually means Impact or Reach was not differentiated.

## Output layout (after the common header)

```markdown
## Scores

| Rank | Feature | Reach | Impact | Confidence | Effort | Score |
|---|---|---|---|---|---|---|
| 1 | <name> | … | … | … | … | … |

## Development Checklist

Implement in rank order; respect dependencies.

- [ ] **1. <Feature name>** (score <n>) — <description>. *(Depends on: …)*
- [ ] **2. …**

## Out of scope

- **<Item>** — reason.
```
