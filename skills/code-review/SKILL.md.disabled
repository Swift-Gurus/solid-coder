---
name: code-review
description: Review an explicit source file or supplied code through the solid-coder aggregate review workflow when the user requests a code review.
---

# Code review

Resolve the user's explicit review target. For a file, use its absolute path; for supplied code, preserve the text and provide a descriptive virtual path with the correct language extension. If the target is missing or ambiguous, ask for it before starting.

Start the existing MCP `flow_start` tool with `flow: "solid-file-review-aggregate"` and `params` containing:

- `target: {"kind": "file", "path": "<absolute path>"}` for a file, or `target: {"kind": "text", "text": "<supplied code>", "virtual_path": "<source filename>"}` for text.
- `context_sources`: the context sources supplied by the user, or `[]` when none are supplied.

Follow the returned step instructions. Complete each requested assignment and submit its output through `flow_next` using the exact returned output shape and assignment identifiers. Reuse the returned `run_id` when present. Treat validation or correction feedback as instructions to repair that submission and continue the same run. Continue until the tool reports terminal completion or failure; a returned assignment is unfinished work.

Use the workflow as the authority for review criteria and output schemas. Preserve the input source throughout the review. If the required MCP tool is unavailable or the workflow fails, report the blocker and the last observed state.

After completion, report actionable findings grounded in the reviewed source, with file/line references and workflow-provided severity when available. Distinguish findings from uncertainty and state explicitly when there are no findings. Claim completion only after the tool confirms it.
