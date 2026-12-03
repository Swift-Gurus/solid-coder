# 02: Return only the retry feedback the model needs

**What to build:** When the model submits a partial flat batch, report which IDs still need results or corrections. Keep accepted results saved and the batch open until every result is accepted.

**Blocked by:** 01, Present the flat review batch as a checklist.

**Status:** Draft for implementation handoff.

- [ ] Script one submission with an accepted result, a rejected result and an omitted result. The response identifies the last two, explains the rejection and reuses the instructions already shown.
- [ ] The response introduces newly eligible work after the final outstanding result is accepted.
- [ ] The corrected submission advances the same run. Accepted work is recorded once and attempt accounting stays scoped to the rejected step. Partial rejection retains its current MCP result contract.
- [ ] A no-output request for ready work still returns the instructions needed to submit it.
