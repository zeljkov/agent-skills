---
handoff: data-cleanup
stage: 2-normalize
saved: 2026-08-22 08:22
---

# Handoff — data-cleanup: 2-normalize

## Goal
Clean a 40,000-row customer CSV so it can be imported into the new CRM: deduplicate, normalize phone/country fields, and flag rows with missing emails.

## Active Task
Normalize the `country` column to ISO 3166-1 alpha-2 codes (was underway when the user paused).

## Constraints & Preferences
- Keep the original CSV untouched; all work on a copy.
- Output must stay UTF-8, comma-delimited, header row preserved.
- User prefers a summary table of changes after each stage, not row-by-row logs.

## Decisions & Rationale
- **Dedupe key = lowercase(email), not full-row hash.** Chosen because many duplicates differ only in name casing/whitespace; full-row hashing missed 312 of them. Rejected fuzzy name matching as too risky for auto-merge.
- **Rows with missing email are flagged, not dropped.** User confirmed sales still wants to call them; dropping was rejected as data loss.
- **Phone normalization to E.164.** Chosen for CRM import compatibility; national formats rejected because the dataset spans 14 countries.

## Completed Actions
- Copied original to working file — outcome: `customers_working.csv` created, 40,112 rows.
- Stage 1 (dedupe) run — outcome: 1,847 duplicates removed, 38,265 rows remain; change summary shown to user and approved.
- Phone column normalized to E.164 — outcome: 37,904 parsed cleanly, 361 unparseable values flagged in new `phone_issue` column.

## Active State
- Working file: `/mnt/user-data/outputs/customers_working.csv` (38,265 rows, 9 columns)
- New columns added so far: `phone_issue`
- Flag value convention: `NEEDS_REVIEW`
- Rows with missing email: 2,090 (not yet flagged — that is stage 3)

## In Progress
Country normalization: mapping table drafted for 11 of 14 countries; "UK"→"GB", "USA"→"US" confirmed with user. Three ambiguous values not yet resolved: "Korea", "Congo", "Virgin Islands".

## Next Steps
1. Ask the user to disambiguate "Korea", "Congo", "Virgin Islands".
2. Apply the completed country mapping to `customers_working.csv`.
3. Proceed to stage 3: flag 2,090 missing-email rows with `NEEDS_REVIEW`.
4. Produce final change-summary table across all stages.

## Critical Context
Exact unparseable phone example the user asked about: `+00 (0) 555-ABC-1234` — agreed to leave as-is and flag.
The three ambiguous country values appear with these exact counts: "Korea" ×214, "Congo" ×31, "Virgin Islands" ×9.
