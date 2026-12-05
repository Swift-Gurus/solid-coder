# Retirement scope correction — October 25, 2026

The user clarified that all solid-coder skills were intended to retire in favor of flow-engine, including spec authoring. This supersedes the narrower retained-skill inventory in the October 23 report. This document records a read-only audit accompanying the spec correction; it does not claim the remaining entrypoints have been disabled.

## Recorded history

- Commit `c3c4628d6bf605bee6687c967db26c161e4b83d7` introduced the retirement ledger and SPEC-070 and archived 14 skill entrypoints and ten agent entrypoints.
- That ledger explicitly retained 11 skills and six plugin agents. The README and Codex plugin metadata still advertise spec-authoring and coding skills.
- The retirement commit has no changes to `skills/build-spec`, `skills/find-spec`, or `skills/validate-spec`.
- Available Git history for `skills/build-spec/SKILL.md` and its disabled counterpart shows no recorded disable-and-restore of that skill. This does not establish what happened in uncommitted work, other clones, unavailable history, or installed caches.

## Archive integrity

All 24 entries in `.claude/docs/legacy-entrypoint-retirement-2026-10-23.json` were checked on October 25: every disabled file exists, every SHA-256 matches the ledger, and none of their original active paths exists. No missing archive, changed archive, or reactivated original was found within that recorded inventory.

The 11 currently active repository skills are build-spec, build-spec-from-code, code, cohesion-cluster, create-type, find-spec, predict-loc-heuristic, predict-loc-skeleton, propose-split, scope-synthesize, and validate-spec. These match the historical retained list; the evidence points to incomplete retirement scope, rather than reversal of the recorded archive operation.

## Remaining work

- Archive every remaining solid-coder skill entrypoint and legacy skill-driven plugin agent recoverably; scan all repository skill roots before close-out.
- Remove recommendations for retired skills from README and plugin metadata; inventory flow-engine replacements without claiming missing workflows exist.
- Update the retirement ledger and discovery checks for the zero-skill target while preserving historical evidence.
- Revalidate SPEC-070 against its corrected scope. Existing validation, scope, and split resources describe the previous requirements and are historical only.
- Distinguish checkout discovery from installed plugin copies and session catalogs. This chat was supplied an active skill catalog, but installed-cache contents and client refresh behavior were not audited here.

Only SPEC-070 and this audit note change in this correction. Runtime retirement and installation are not performed by this documentation update.
