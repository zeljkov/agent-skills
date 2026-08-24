# Kano

Classify every feature by how its presence or absence affects satisfaction.

- **Basic (must-be)** — expected; absence causes dissatisfaction, presence is barely noticed. Core value and anything users assume exists.
- **Performance** — more is better; satisfaction scales with how well it is done.
- **Delighter (attractive)** — unexpected; presence delights, absence is not missed.
- **Indifferent** — users don't care either way. Candidates to drop.
- **Reverse** — some users actively dislike it. Flag and usually exclude.

Ideal Kano uses survey data. Without it, classify from the organizer's reading of the actors and outcomes in the plan, and say so in Assumptions.

## Discipline check

Basics plus Performance should cover the core value. If Delighters outnumber Basics, the plan is probably missing table-stakes or you are over-crediting novelty. A dependency target cannot be Indifferent or Reverse if anything non-Indifferent depends on it.

## Output layout (after the common header)

```markdown
## Development Checklist

Deliver all Basics first, then Performance features, then Delighters. Indifferent and Reverse items are not on the checklist.

### Basic

- [ ] **<Feature name>** — <description>. *(Depends on: …)*

### Performance

- [ ] ...

### Delighter

- [ ] ...

### Indifferent / Reverse (not planned)

- **<Feature name>** — why users would not value it (or would dislike it).

## Out of scope

- **<Item>** — reason.
```
