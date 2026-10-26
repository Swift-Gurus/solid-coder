---
number: SPEC-070
feature: legacy-entrypoint-retirement
type: feature
status: in-progress
parent: SPEC-001
blocked-by: []
blocking: []
---

# Reversible Legacy Entrypoint Retirement

## Description

Retire all solid-coder skill entrypoints in favor of flow-engine, including standalone coding, spec authoring, code-to-spec analysis, spec validation, and their helper skills. Preserve recoverable instructions and internal implementation while removing automatic skill discovery and skill-driven agent entrypoints; legacy healthcheck and Apple tooling remain runtime capabilities within the existing MCP boundary. The October 23 retirement implemented only a subset of this intent, so this spec remains in progress and its historical evidence does not establish completion. Installation into running clients remains outside checkout implementation scope and must be reported separately.

Scope correction, October 25, 2026: the user confirmed that retaining spec-authoring or coding skills was not intended. The original ledger and validation resources describe the narrower partial retirement and remain historical evidence; references there to 11 retained skills, six retained plugin agents, and completed checks do not satisfy the corrected target. See `resources/scope-correction-2026-10-25.md` for the repository audit and remaining gaps.

Checkout implementation, October 25, 2026: all remaining entrypoints are now archived, including the project version-bumper skill. The ledger retains its original partial-retirement inventory under `partial_retirement_2026_10_23` and records the current 42 archives and zero active skill/legacy-agent target. See `resources/retirement-completion-2026-10-25.md` for checks and remaining rollout/replacement-workflow limits; previous scope-assessment artifacts remain historical.

## Input / Output

| | Detail |
|---|---|
| Input | Repository MCP host manifests, tool registrations, skill/agent entrypoints, and the retained capability inventory. |
| Output | Four configured MCP servers advertising the existing 18 retained tools; zero discoverable solid-coder skills and zero legacy skill-driven plugin agents. Flow-engine is the workflow entrypoint, including for future spec-authoring workflows. Hosts retain discovered descriptors for their session, so checkout changes alone do not prove running clients have refreshed. |
| Evidence | The versioned retirement ledger in `.claude/docs/legacy-entrypoint-retirement-2026-10-23.json` supplies historical tool names, archive paths, hashes, removed manifest entries, and restoration instructions. Its original validation resources cover partial retirement only; updated evidence must cover the corrected zero-skill target. |

## User Stories

### US-1: Retain the required MCP surface

As a developer, I want only the MCP capabilities used by the retained workflows advertised so that clients stop selecting obsolete orchestration tools.

- The configured docs, pipeline, flow-engine, and Apple servers advertise exactly the 18 retained tools listed in the retirement ledger, with retained descriptions, input/output schemas, and metadata identical to their pre-retirement descriptors.
- The four disabled docs tools and ten disabled pipeline tools listed in the ledger are absent from discovery and return an unknown-tool result when invoked through MCP.
- Neither repository host manifest configures the specs MCP server, while its source, CLI scripts, and gateway operations remain available for explicit use.
- Legacy healthcheck, workflow review, and the archived comparison harness reference only retained MCP capabilities; the harness can still construct its explicit legacy review prompt.

### US-2: Preserve recoverable instructions

As a maintainer, I want all solid-coder skills and legacy skill-driven plugin agents removed from automatic discovery with their copies intact so that workflow execution goes through flow-engine and archived instructions remain recoverable.

- All solid-coder skill entrypoints are absent under active discovery filenames and preserved under recorded disabled filenames with byte-identical contents, including the 14 already retired, the 11 still active in the October 23 ledger, and the project version-bumper skill. Inventory any additional skill roots or entrypoints before declaring completion; this includes spec authoring and internal helper skills, without exceptions.
- All legacy skill-driven plugin agents are disabled recoverably, including the six previously retained agents and the ten already archived. The project review agent may remain only as a direct flow-engine client with no active skill dependency; workflow-owned delegation is separate from legacy skill orchestration.
- Fresh repository discovery returns zero solid-coder skills and zero legacy skill-driven plugin agents. This does not retire unrelated skills from other plugins or system-provided skills.
- Repository documentation and plugin prompts no longer advertise skill commands for coding or spec authoring. Any advertised workflow replacement resolves to an executable flow-engine workflow; missing replacements are recorded as migration gaps, without re-enabling skills as fallback.
- The ledger contains the original/destination paths and content hashes for every archived entrypoint, exact removed server registrations, and explicit recovery instructions. Historical inventories are labeled as partial retirement evidence rather than the final target.

### US-3: Keep retirement bounded

As a maintainer, I want retirement to affect entrypoint exposure so that existing implementation remains available while the supported surface is reduced.

- Disabling MCP exposure preserves the underlying decorated callables, handlers, scripts, and schemas; direct internal calls remain available, and an unrestricted registration policy continues to expose all supplied tools.
- Legacy healthcheck's native rules, flow-engine behavior, and the six Apple build/test/lint tool contracts remain unchanged by this retirement.
- Global client settings and installed plugin caches are untouched; the evidence report distinguishes checkout verification from unperformed installation and live-model checks, identifies stale installed skill catalogs as a separate rollout gap, and does not declare live-client retirement complete from checkout evidence alone.

## Connects To

| Direction | Target | Relationship |
|---|---|---|
| Parent | SPEC-001 | Narrows current entrypoints; historical implementation records are not erased. |
| Preserves | SPEC-036 bundled workflows | Flow-engine remains enabled; unfinished bundled refactor and workflow requirements remain open. |
| Preserves | SPEC-055 and SPEC-069 | Native legacy/workflow rules and source-backed review evidence remain valid within their recorded scope. |
| Consumes | Repository host manifests and registration policies | Select the active MCP surface during server construction. |
| Consumes | Skill/agent discovery and retirement ledger | No solid-coder skill entrypoint remains discoverable; archived filenames retain recoverable instructions. |
| Produces | Host sessions and legacy comparison harness | Fresh sessions receive the retained MCP surface without legacy skills; the harness explicitly reads archived instructions as data. |

## Technical Requirements

Tool registration filters apply before both descriptor publication and dispatch registration. An omitted filter preserves prior registration behavior; an empty filter exposes no tools. Filtering must not replace decorated functions or prevent explicit internal invocation. The dedicated flow-engine and Apple registrations remain intact.

Archive instruction files by filename change rather than content rewrite. Keep helper scripts and schemas in place. The old comparison harness selects the archived prompt explicitly and keeps batch-findings submission; it must not request the retired single-findings permission.

Apply retirement to every plugin skill entrypoint, including spec authoring, coding, type creation, spec navigation, validation, and scope-measurement helpers. Disable the remaining legacy skill-driven agents and remove skill recommendations from host metadata and documentation. Preserved instructions may inform future flow-engine workflows, but must not remain automatically discoverable or be invoked as fallback orchestration. This spec owns retirement and discovery verification; replacement workflow implementation is separate migration work and its availability must be inventoried rather than assumed.

This scope covers repository-controlled discovery only. Existing installed plugin copies, cached client instructions, client restarts, and permanent source deletion are excluded from implementation here, but their unverified rollout status must be explicit. It does not close broader historical specs, implement new config precedence, or claim new live healthcheck comparison results. Existing validation and scope-assessment artifacts predate the corrected scope and require revalidation before close-out.

## Test Plan

### Registration and host contracts

- When unrestricted, allowlisted, and empty registration policies are supplied, registration exposes the selected descriptors and dispatchers while preserving direct callable behavior.
- When the four configured servers initialize, all 18 retained descriptors match baseline and all 14 retired docs/pipeline RPC calls return unknown-tool results.
- When both host manifests are inspected, neither registers specs and the preserved specs source and CLI remain available.

### Discovery and consumers

- When instruction discovery scans the checkout, every archived file matches its ledger hash, zero solid-coder skills are discoverable, and no legacy skill-driven plugin agent remains active.
- When repository metadata and documentation are inspected, they advertise flow-engine entrypoints and do not recommend retired skill commands, including spec-authoring commands.
- When replacement workflows are inventoried, every advertised workflow resolves through flow-engine and absent replacements are recorded as open migration gaps.
- When fresh-host and installed-client inventories are compared, stale catalogs are identified separately and unperformed refresh/install checks remain explicitly unverified.
- When healthcheck, workflow, and harness tool references are checked, each belongs to the retained surface and the archived prompt constructs without unresolved placeholders.
- When non-live test groups and Ruff run, the evidence records their outcomes, existing skips, and infrastructure failures separately without claiming unperformed live-model validation.

## Diagrams

### Connection

```mermaid
flowchart LR
  Manifest[Host manifests] --> Host[MCP host session]
  Policy[Retained tool inventory] --> Registration[Server registration]
  Registration --> Host
  Active[Zero skill and legacy agent entrypoints] --> Discovery[Fresh instruction discovery]
  Archive[Disabled instruction copies] --> Harness[Explicit legacy comparison harness]
  Ledger[Retirement ledger] --> Archive
  Ledger --> Policy
```

### Flow

```mermaid
flowchart TD
  A[Inspect requested entrypoint] --> B{Retained?}
  B -->|MCP yes| C[Publish and dispatch unchanged descriptor]
  B -->|MCP no| D[Exclude descriptor and dispatcher]
  B -->|Legacy skill or skill-driven agent| F[Archive exact bytes with disabled suffix]
  B -->|Direct flow-engine review agent| E[Check no active skill dependencies]
  D --> G[Keep internal implementation]
  F --> H[Record hash and restoration path]
```

### Sequence

```mermaid
sequenceDiagram
  participant Client
  participant Host
  participant Server
  participant Harness
  Client->>Host: Start fresh repository configuration
  Host->>Server: Initialize configured server
  Server-->>Host: Retained tool descriptors; no legacy skill entrypoints
  Client->>Server: Invoke retired RPC
  Server-->>Client: Unknown tool
  Harness->>Harness: Read archived prompt explicitly
```

## Definition of Done

- [x] Historical partial-retirement evidence and archive restoration data are preserved.
- [ ] Every corrected acceptance criterion has current evidence, with verification limits identified.
- [x] The complete zero-skill and zero-legacy-agent inventory is recorded with recoverable archive hashes.
- [x] Repository metadata and documentation reflect flow-engine entrypoints, and missing replacement workflows are explicitly inventoried.
- [x] Non-live regression and discovery checks cover the corrected scope; historical passing results are not reused as proof of new requirements.
- [x] Checkout completion and installed-client refresh status are reported separately.
- [x] Broader workflow backlog and client installation/live verification are not represented as completed by this spec.
- [ ] Scope validation findings are resolved or explicitly accepted for retrospective close-out.
