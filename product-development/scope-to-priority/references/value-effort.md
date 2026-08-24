# Value vs. Effort (2×2)

Rate every feature High/Low on **value** (benefit to the actors in the plan) and High/Low on **effort** (coarse relative size — not an estimate). Place it in a quadrant:

- **Quick wins** — high value, low effort. Do first.
- **Big bets** — high value, high effort. Plan deliberately; core value usually lives here or in Quick wins.
- **Fill-ins** — low value, low effort. Do when convenient.
- **Money pits** — low value, high effort. Exclude unless a dependency forces it.

## Discipline check

If everything is "high value", the value axis was not applied — force a split near the median. A dependency target cannot be in a lower-priority quadrant than its dependents (order: Quick wins > Big bets > Fill-ins > Money pits); pull it up and note it.

## Output layout (after the common header)

```markdown
## Development Checklist

Implement Quick wins, then Big bets, then Fill-ins; respect dependencies.

### Quick wins

- [ ] **<Feature name>** — <description>. *(Depends on: …)*

### Big bets

- [ ] ...

### Fill-ins

- [ ] ...

### Money pits (not planned)

- **<Feature name>** — why the cost outweighs the value.

## Out of scope

- **<Item>** — reason.
```
