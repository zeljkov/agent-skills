# Ranked Order

Produce a single numbered sequence: the order in which features should be built. No categories, no scores.

Rank by: core value first, then features that unlock the most other features (dependency fan-out), then remaining features by benefit to the actors in the plan. Give a one-line reason for each position so the ranking is explainable.

## Discipline check

Every dependency must appear before the features that depend on it. No ties — if two features seem equal, pick one and state why.

## Output layout (after the common header)

```markdown
## Development Checklist

Implement top to bottom.

- [ ] **1. <Feature name>** — <description>. *Why here:* <one line>. *(Depends on: …)*
- [ ] **2. …**

## Out of scope

- **<Item>** — reason.
```
