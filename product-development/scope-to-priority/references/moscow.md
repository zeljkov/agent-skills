# MoSCoW

Assign every feature to exactly one category.

- **Must have** — without it, the delivery fails; the requirement is not met. Test: "if this is missing, do we ship at all?" If the honest answer is "we'd still ship", it is not a Must. The core value always lives here.
- **Should have** — important, painful to omit, but there is a workaround or it can follow shortly after.
- **Could have** — desirable, improves the experience, first to drop when time runs out.
- **Won't have (this time)** — explicitly out of scope now. A scope fence, not a trash bin. Put the source plan's Out-of-scope items here, plus anything you consciously defer.

## Discipline check

Everything feels like a Must to the requester. Use these targets (from DSDM, the origin of MoSCoW) as a sanity check on the finished list:

- **Must have: no more than ~60%.** If much more than that lands here, re-examine — an inflated Must list means prioritization hasn't happened.
- **Could have: around ~20%.** This is the contingency. When time runs out, Coulds are dropped instead of the deadline slipping, so a nearly empty Could list means there is no slack to cut. Promote the weakest Shoulds or look for genuine nice-to-haves that were left out.
- **Should have: the remainder (~20%).** Together, Should and Could make up roughly 40%.

These are guidance, not hard limits — a list at 65% Must is not invalid, but it deserves a second look. DSDM measures the percentages in *effort* (time to build), not in number of features; counting features is an acceptable proxy for a checklist, but be aware that a few very large Musts can hide an over-committed scope. Where effort estimates exist, prefer them.

A dependency target must be in the same or a higher category than everything depending on it.

## Output layout (after the common header)

```markdown
## Development Checklist

Implement in MoSCoW order; within a category, respect the listed dependencies.

### Must have

- [ ] **<Feature name>** — <description from source>. *(Depends on: … — omit when none)*

### Should have

- [ ] ...

### Could have

- [ ] ...

### Won't have (this time)

- **<Feature name>** — why it is consciously excluded from this scope.
```

Omit empty categories except Must have, which must never be empty.