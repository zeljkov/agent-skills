# master-resume-builder — maintainer notes

Documentation for the maintainer. The skill does not read this file at runtime.

## Sibling skill

`resume-review-council` tailors a resume to one specific posting and assumes a decent base already exists. This skill builds that base. The intended pipeline:

1. `master-resume-builder` → produces `master-resume-<YYYYMMDD>.md` + `career-records-<YYYYMMDD>.md`
2. `resume-review-council` → consumes `master-resume-<YYYYMMDD>.md` plus a job posting; its Surgeon may also pull from `career-records-<YYYYMMDD>.md`

The two skills deliberately do **not** name each other in their SKILL.md or reference files, so that one skill's session never loads the other's context. The link is described generically ("tailoring is a separate later step").

## What to keep in sync

Because the skills don't reference each other, shared material is copied, not shared. When you change any of it in one skill, check the other.

- **Charter rules** — four are common to both: never invent metrics, clean single-column format, preserve the user's voice, every stage leaves a handoff file.
- **Session mode and stage checkpoint** — same pacing question and checkpoint steps.
- **Handoff protocol** — same structure, self-containment test, and resume procedure. The differences are intentional: filenames, frontmatter fields, and what must be inlined (this skill: the raw sources; the sibling: the job description).

## Handoff filenames

- This skill: `handoff-builder-<stage>-<member>-<YYYYMMDD>.md`
- Sibling skill: `handoff-council-<stage>-<member>-<YYYYMMDD>.md`

The `builder`/`council` infix keeps the two skills' handoffs from colliding in a shared workspace folder (both have a Surgeon and a Stress Test), and the frontmatter `handoff:` key names the producing skill so a session can refuse a file that belongs to the other one. The `handoff-` prefix marks working files, as distinct from the dated deliverables (`career-records-`, `master-resume-`).
