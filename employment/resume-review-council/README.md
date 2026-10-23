# resume-review-council — maintainer notes

Documentation for the maintainer; the skill does not read this file at runtime.

## Sibling skill

`master-resume-builder` builds a master resume (`master-resume-<YYYYMMDD>.md`) and career records (`career-records-<YYYYMMDD>.md`) from raw career content, with no job description involved. `resume-review-council` is the next stage: it tailors that master resume to one specific posting.

The two skills deliberately do **not** name each other in their SKILL.md or reference files, so that one skill's session never loads the other's context. When a user has no job description, this skill suggests building a master resume first, in generic wording.

## Keep in sync by hand

Because the skills don't reference each other, shared content is copied. When you change one of these in one skill, make the same change in the other.

- **Charter rules:** never invent accomplishments or metrics, clean single-column format, preserve the user's voice, every stage leaves a handoff file.
- **Handoff protocol:** same structure, self-containment test, and resume procedure; the filenames, frontmatter fields, and what must be inlined differ.

## Handoff naming

- This skill: `handoff-council-<stage>-<member>-<YYYYMMDD>.md`
- Sibling skill: `handoff-builder-<stage>-<member>-<YYYYMMDD>.md`

The `council`/`builder` infix keeps the two skills' handoffs from colliding in a shared workspace folder (both have a Surgeon and a Stress Test), and the frontmatter `handoff:` key names the producing skill so a session can refuse a file that belongs to the other one. The date suffix matches the dated master-resume and career-records files, so a folder listing reads as one dated set.
