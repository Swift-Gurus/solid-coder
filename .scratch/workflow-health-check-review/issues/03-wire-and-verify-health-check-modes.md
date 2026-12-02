# 03: Use the repaired workflow beside the legacy checker

**What to build:** Exercise the repaired flat workflow through its existing pre-write route and verify the non-workflow route still selects the existing checker and tools.

**Blocked by:** 01, Present the flat review batch as a checklist. 02, Return only the retry feedback the model needs.

**Status:** Draft for implementation handoff.

- [ ] The write gate offers `legacy` and `workflow`. Offline checks prove both configured routes receive the expected proposed source, use the expected tools and preserve gate outcomes on checker failure.
- [ ] The workflow route reaches the compact prompt and brief retry feedback with the established flat submission contract. The real fixture's scripted flow completes and preserves expected output and scoring.
- [ ] Run the focused checks, complete offline suite and lint. Then run fixture-1 once through the workflow gate with `--live --model codex --mode workflow --fixture fixture-1`. The existing `codex` profile selects `gpt-5.6-terra`. Capture the model's submissions, outcome, retries, turns, tokens and elapsed time, including evidence on failure.
