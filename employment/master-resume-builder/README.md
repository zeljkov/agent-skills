# master-resume-builder — maintainer notes

This file is documentation for the maintainer. It is not read by the skill at runtime.

## Sibling skill

The sibling skill `resume-review-council` tailors a resume to one specific posting; it assumes a decent base already exists. This council builds that base.

The two skills deliberately do **not** name each other in their SKILL.md or reference files, to avoid one skill's session loading the other's context and consuming tokens. The handoff is described generically ("tailoring is a separate later step"). The intended pipeline:

1. `master-resume-builder` → produces `master-resume-<YYYYMMDD>.md` + `career-records-<YYYYMMDD>.md`
2. `resume-review-council` → consumes `master-resume-<YYYYMMDD>.md` plus a job posting; its Surgeon may also pull from `career-records-<YYYYMMDD>.md`

**Shared rules:** both skills' `SKILL.md` charters contain the same four rules: never invent metrics, clean single-column format, preserve the user's voice, and every stage leaves a handoff file. The skills don't reference each other, so these rules are copied, not shared. When you change one of them in one skill, make the same change in the other.

## Handoff protocol

Both skills implement the same stage-handoff protocol, documented in the **handoff protocol** section of each skill's SKILL.md. Every council member ends its stage by writing one self-contained markdown file — input, communication, process, results report — into the workspace folder, so the user can stop after any stage and resume in a brand-new session with that file as the only input.

- This skill's files: `handoff-builder-<stage>-<member>-<YYYYMMDD>.md`
- Sibling skill's files: `handoff-council-<stage>-<member>-<YYYYMMDD>.md`

The distinct `builder`/`council` infix keeps the two skills' handoffs from colliding in a shared workspace folder (both have a Surgeon and a Stress Test), and the frontmatter `handoff:` key names the producing skill so a session can refuse a file that belongs to the other one. The `handoff-` prefix plus the date suffix marks these as tentative mediating files, distinct from the dated deliverables (`career-records-`, `master-resume-`).

**Protocol sync:** the two handoff-protocol sections share their structure, self-containment rule, and resume procedure but differ in filenames, frontmatter fields, and what must be inlined (this skill: the raw sources; the sibling: the job description). When editing one, check the other.