# Checkout retirement evidence — October 25, 2026

## Changes

- Renamed the 11 remaining plugin skill entrypoints, the project version-bumper skill entrypoint, and six legacy plugin-agent entrypoints to `.disabled`, without changing their bytes.
- The ledger now records 26 archived skills and 16 archived agents. Its historical partial-retirement inventories and validation results remain under `partial_retirement_2026_10_23`.
- The linked `.agents/skills/version-bumper` directory exposes no active skill file because its target entrypoint is disabled. Its script remains available for explicit maintenance use.
- Retained `.claude/agents/review-test.md` as a direct flow-engine client and removed its Skill permission.
- Removed Codex plugin skill-directory advertising and skill-based default prompts; updated both plugin descriptions, README, and architecture overview for flow-engine entrypoints.
- Strengthened discovery tests to reject any active skill or legacy plugin agent, inspect project and linked skill roots, require complete archive coverage, and check the direct review agent and plugin metadata.

## Checks

- All 42 archives match ledger SHA-256 values and their committed pre-retirement bytes; all original active paths are absent.
- Zero discoverable skills in `skills`, `.claude/skills`, and linked `.agents/skills`; zero active legacy agents in `agents`.
- Retirement contracts and pipeline workflow boundary: 9 tests passed.
- Pipeline server, release-smoke unit tests, legacy healthcheck batch behavior, and gate-flow MCP configuration: 32 tests passed.
- Ruff on the changed retirement test and Git whitespace checks passed.

The release-smoke unit tests are not a live installation smoke run. No global configuration, installed plugin cache, client session, or running MCP server was refreshed. The current chat may retain its startup skill catalog. Spec-authoring and standalone coding replacement workflows remain open migration gaps; this work does not implement them. SPEC-070 remains in progress pending its wider validation/close-out requirements.

Release preparation: both plugin manifests were bumped from 1.7.22 to 1.7.23 using the preserved maintenance script. Its required copied-package release smoke passed with Desktop Python, both hosts' MCP endpoints, all hook startups, and invalid-configuration write-gate denial. This is separate from installing or refreshing the user's running client.

## Separate legacy reviewer finding

The supplied Codex execution log contains thread `01a1750f-4b2f-7a43-bd14-ab1fa5133b94` and its final incomplete-review error: overlapping DRY matches could not be inspected because no Read tool was available and alternatives were prohibited. No submission was made in that reported attempt.

The prompt at `mcp-server/prompts/constraints.md` prohibits shell/file-operation alternatives and requires Read; `mcp-server/health/health_prompt_builder.py` appends it to the legacy reviewer prompt. However, `mcp-server/hooks/prevent_bash_file_write.py` already configures the source-read gate with `read_gate=None`. The prompt therefore claims enforcement that this checkout no longer enables for ordinary source-file shell reads. Chunk-read and write restrictions remain separate.

The pipeline MCP callable registry and retained allowlist expose no file-reading tool. A separate local Llama dispatcher declares a virtual `mcp__pipeline__read_file`, but that declaration does not register a tool for Codex MCP sessions. Changing the Codex strategy's unused `allowed_tools` argument alone does not establish a working reading capability.

Another chat owns the tool fix. After this investigation, the user separately authorized removing the stale Read-only prompt restriction. The shared prompt now permits available native readers, MCP readers, and read-only shell commands while preserving required workflow submissions. The legacy healthcheck and shell-write hook tests passed (56 tests). No gate, search, reader, or runtime capability file was modified here; availability of a new reader is not claimed.
