# 02: Return only the retry feedback the model needs

**What to build:** When the model submits a partial flat batch, report what is missing and what failed validation, using the existing IDs. Include instructions for newly eligible work and keep accepted work saved.

**Blocked by:** 01, Present the flat review batch as a checklist.

**Status:** Draft for implementation handoff.

- [ ] Script one submission with an accepted result, a rejected result and an omitted result. The response identifies the last two, explains the rejection and reuses the instructions already shown.
- [ ] A response that also introduces newly eligible work presents its instructions once.
- [ ] The corrected submission advances the same run. Accepted work is recorded once and attempt accounting stays scoped to the rejected step. Partial rejection retains its current MCP result contract.
- [ ] A no-output request for ready work still returns the instructions needed to submit it.
