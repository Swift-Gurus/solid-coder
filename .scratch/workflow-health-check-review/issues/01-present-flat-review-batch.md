# 01: Present the flat review batch as a checklist

**What to build:** Return the agreed flat prompt through the existing `flow_start` and `flow_next` path. Show workflow instructions, target-to-workflow assignments, one checklist row per pending step instance, and one shared output schema. Use the analysis already produced by the selected workflow.

**Blocked by:** None.

**Status:** Draft for implementation handoff.

- [ ] Fixture-1 lists each target once, shows each workflow's instructions once and gives every presented ID one checklist row with the correct task and relevant analysis.
- [ ] Schema definitions retain existing named outputs and field descriptions. The schema does not grow another definition when an identical task is assigned to an additional target.
- [ ] Scripted results sent using IDs from the tool response validate and advance through the existing flat mapper. Include an analysis-dependent task and targets whose analysis differs.
- [ ] Capture the failing presentation regression before production edits and verify the fix offline.
