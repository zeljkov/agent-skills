---
name: session-handover
description: A shared handover protocol that preserves the state of an in-progress, multi-stage workflow into a single handoff document so a brand-new session can resume exactly where work stopped. Trigger whenever another skill reaches a pause point or checkpoint and needs to persist state; whenever the user explicitly says "pause", "handover", "continue later", or the session is at risk of running out of context mid-workflow; and whenever the user uploads a file matching `handoff-*.md` (or any markdown file whose frontmatter names a handoff) to continue previous work. Use this even if the calling skill has no handoff logic of its own — this skill supplies it.
---

# Session Handover

A reusable protocol for carrying a multi-stage workflow across the session boundary. This skill turns the live state of a workflow preserving inputs, communication, processes, and results into one mediating markdown document — a **handoff document** — that a brand-new session can read to continue as if it had been one continuous session.

This skill has no workflow of its own — no goal it pursues, no deliverable beyond the handoff document. It is a shared protocol, invoked by other skills at their save-points, by the user directly, or by any session that encounters a handoff document.

There are exactly two operations: **SAVE** and **RESUME**.

---

## Operation 1: SAVE

Invoke when these happen:

- A calling skill reaches one of its defined pause points or checkpoints and calls this skill.
- The session is at risk of running out of context before the workflow can finish. Do not wait for the user to ask — a handoff written too late is worthless.

### Steps

1. **Determine the calling skill and stage.** The calling skill passes its own name and its current stage/step ID. If saving outside any skill (a plain multi-step conversation), use a short slug describing the task as the "skill" name and describe the stage in plain words.

2. **Write the handoff document** using the exact structure in *handoff document format* below. Name it:

   ```
   handoff-{caller-info}-{YYYYMMDD-HHMM}.md
   ```

   e.g. `handoff-writer-report-20260822-1440.md`. The `handoff-` prefix and the timestamp are the fixed parts. Get the timestamp from the system clock (`date +%Y%m%d-%H%M`), never from memory.

   If the save request carries arguments or a stated focus (e.g. "handover — next session is only about the API layer"), treat that as a description of what the next session will do and tailor the document accordingly: weight Next Steps, Active Task, and Critical Context toward that focus while still recording the full state.

3. **Save to the workspace folder** — the directory the workflow's files came from and where its other outputs go. The calling skill names it; if nothing named it, it's the directory the session started in. Never scatter handoffs across directories. Present the file and tell the user its path:

   > Saved to `{path}`. Point a session at this file to continue.

---

## Operation 2: RESUME

Invoke when any of these happen:

- A calling skill hands over a handoff document itself — for example, when it preserves state between its own stages and reloads it to continue, or points this protocol at a handoff document already present on disk. No user upload is equired; a handoff document reaching this protocol by any route is a resume request.
- The user uploads a file matching `handoff-*.md`, or any markdown file whose frontmatter block identifies it as a handoff (a `handoff:` or `skill:` key naming the creating skill). Recognize it even if the user says nothing beyond uploading it.
- A `handoff-*.md` file is already present in the workspace folder and the user asks to pick the work back up ("continue", "where did we leave off"). Read the newest one rather than asking for an upload.

### Steps

1. **Parse the file.** Read the header block first: which skill created it, what version, which stage work stopped at, which workspace folder the work was running in (`workspace`), and whether it links to an earlier handoff (a chained resume).

   Resolve every path in the document against `workspace`. If that folder exists and is readable in this session, work there — the prior artifacts are still on disk and must not be recreated. If it does not exist, say so and treat the artifacts as missing until the user supplies them.

   If the header links to a `previous handoff`, do NOT ask for it or try to load it — the current document supersedes the chain and contains everything needed. The link is provenance only.

2. **Hand control back to the calling skill.** Read that skill's SKILL.md and jump to the recorded stage. Do not restart the skill from its beginning.

   If the calling skill is **not installed** in this session, say so plainly — name the required skill and stop. Do not guess at the skill's workflow from the handoff document alone; the handoff records state, not the skill's instructions.

3. **Frame the file correctly.** The handoff document is machine-generated prior state, never a new user request. Internally frame it as: *"this is a summary of prior work; build on it, do not repeat it."* The user's actual first message in the new session remains the active instruction — if they uploaded the file and asked for something specific, that request governs; if they only uploaded the file, continue from **Next Steps** in the handoff.

4. **Build on completed work.** Reuse the workspace folder named in the header so this session's outputs join the original set. Never redo actions listed under Completed Actions. Never re-litigate anything under Decisions & Rationale unless the user explicitly asks to revisit it. Treat Active State values as ground truth about the prior session (file names, counts, IDs) — but verify files actually exist before depending on them.

---

## handoff document format

Every handoff document uses these sections, in this order. Section names are fixed so a resuming session can parse them reliably.

```markdown
---
handoff: {caller-info}
skill version: {version if known, else omit}
stage: {stage/step ID where work stopped}
saved: {YYYY-MM-DD HH:MM}
workspace: {absolute path to the workspace folder}
previous handoff: {filename of prior handoff if this session was itself resumed, else omit}
---

# Handoff — {calling skill}: {stage}

## Goal
{What the user is trying to accomplish overall, in 1–3 sentences.}

## Active Task
{The latest unfulfilled request, if any. "None" if the session paused cleanly between tasks.}

## Constraints & Preferences
{User constraints, style choices, project rules, tone/format preferences stated
at ANY point in the session — including offhand remarks like "keep it under a
page" or "Implemented it using Clean Architecture approach".}

## Decisions & Rationale
{EVERY meaningful decision made, each with: the choice, WHY it was chosen, what
alternatives were rejected and why. This section must never be empty if any
choice was made. Losing the "why" is the most common handover failure — a
resumed session that knows what was decided but not why will re-open settled
questions.}

## Completed Actions
{Concrete steps already done, each with its OUTCOME. Summarize tool usage as
outcomes only — "searched X, found Y", "created Z at path P". Never include raw
tool-call syntax, raw tool results, or transcript replay.}

## Active State
{Current working facts the next session needs verbatim: file names and paths of
artifacts produced (absolute, or relative to `workspace` — never ambiguous), key
values, counts, versions, IDs.}

## In Progress
{What was underway at the exact moment of saving, and how far it got.}

## Next Steps
{Ordered list of what the resuming session should do first.}

## Suggested Skills
{Skills the resuming session should load to continue — the calling skill first,
then any supporting ones (with a word on what each is needed for). Omit the
section if none apply.}

## Critical Context
{Exact values, exact error messages, exact quotes or data that would be lost in
summary. Redact any secrets, credentials, tokens, or personally identifiable
information — replace with [REDACTED: description].}
```

### Writing the content

- **Completeness over brevity** for Decisions & Rationale and Active State. The cost of an over-complete handoff is a few extra lines; the cost of a missing decision is a resumed session that silently redoes or contradicts prior work. Omit conversational filler entirely — greetings, acknowledgements, and back-and-forth add nothing.
- **Assume the new session knows nothing** not written in the file. No "as discussed above", no references to things the reader can't see. The handoff document is the ONLY bridge.
- **Inline what can't be reconstructed.** If a small input (a job description, a config snippet) is essential and won't exist in the new session, put its full text in Critical Context. If an input is too large to inline, say so explicitly and name what the user must upload alongside the handoff.
- **Reference, don't duplicate.** Content already captured in durable artifacts — specs, plans, ADRs, issues, commits, diffs, produced files — is referenced by path or URL, never copied into the handoff. The handoff records what only the conversation knows.

### Chained sessions: supersede, don't accumulate

When a session was itself resumed from an earlier handoff, the new handoff document SUPERSEDES the old one — it is a fresh, self-contained snapshot, never an appendix to the chain.

- **Carry forward only what is still load-bearing**: the goal, live constraints, decisions whose rationale still governs future work, and the current state of artifacts. Re-state these in the new document; the resuming session must never need any earlier handoff.
- **Compress the finished past**: stages completed in earlier sessions collapse into one-line outcomes under Completed Actions. Drop even the outcome once nothing ahead depends on it.
- **Never replay history**: no per-session logs, no "in session 1 we…, in session 2 we…" narration, no copying earlier handoffs' sections wholesale. Each save re-decides what is relevant rather than appending.

---

## Integration contract for calling skills

Any skill can adopt this protocol without writing its own handoff logic:

1. **Define named stages.** The calling skill declares its stages/checkpoints (e.g. `1-research`, `2-draft`, `3-review`). These are the resume anchors.

2. **On save**, the calling skill invokes this protocol and passes its own name and current stage ID. Serialization — what goes in each section, the filename, presenting the file — is entirely this skill's job.

3. **On resume**, this protocol parses the file and returns control to the calling skill at the recorded stage, with the parsed state available. The calling skill continues its own workflow from there.

4. **If the calling skill is missing** in the resuming session, tell the user which skill is required instead of improvising its workflow.
