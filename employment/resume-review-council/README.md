# resume-review-council — maintainer notes

This file is documentation for the maintainer. It is not read by the skill at runtime.

## Sibling skill

`master-resume-builder` is the companion skill: it builds a master resume (`master-resume-<YYYYMMDD>.md`) plus the career records (`career-records-<YYYYMMDD>.md`) from raw career content, with no job description involved. `resume-review-council` is the next stage — it tailors that master resume to one specific posting.

The two skills deliberately do **not** name each other in their SKILL.md or reference files, to avoid one skill's session loading the other's context and consuming tokens. When a user has no job description, this skill suggests building a master resume first, in generic wording.

**Shared rules:** both skills' `SKILL.md` charters contain the same four rules: never invent metrics, clean single-column format, preserve the user's voice, and every stage leaves a handoff file. The skills don't reference each other, so these rules are copied, not shared. When you change one of them in one skill, make the same change in the other.

## Handoff protocol

Both skills implement the same stage-handoff protocol, documented in the **handoff protocol** section of each skill's SKILL.md. Every council member ends its stage by writing one self-contained markdown file — input, communication, process, results report — into the workspace folder, so the user can stop after any stage and resume in a brand-new session with that file as the only input.

- This skill's files: `handoff-council-<stage>-<member>-<YYYYMMDD>.md`
- Sibling skill's files: `handoff-builder-<stage>-<member>-<YYYYMMDD>.md`

The distinct `council`/`builder` infix keeps the two skills' handoffs from colliding in a shared workspace folder (both have a Surgeon and a Stress Test), and the frontmatter `handoff:` key names the producing skill so a session can refuse a file that belongs to the other one. The `handoff-` prefix plus the date suffix marks these as tentative mediating files, distinct from the deliverables (the application-named resume and interview plan).

The load-bearing rule here is that **the full job description is inlined in every handoff file**. It is the one input no later member can reconstruct, and a resumed session that lacks it would have to guess — which the charter forbids. The stage-4 handoff doubles as a runnable interview plan.

**Protocol sync:** the two handoff-protocol sections share their structure, self-containment rule, and resume procedure but differ in filenames, frontmatter fields, and what must be inlined. When editing one, check the other.