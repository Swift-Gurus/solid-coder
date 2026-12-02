# MCP argument validation and flow_next recovery

## Status and scope

Completed locally under the user's replacement plan approved November 6. The registration split previously awaiting a decision is now implemented. Write review remained enabled throughout. No live tests, release, staging or commits were performed. Preserve unrelated working-tree work.

The four-request default live-gate contract remains unchanged. Classification prompts, workflow scoring, fixture expectations, flow_start's schema and the inactive pipeline registration were not changed.

## Evidence and regression history

The saved failing call is from `.solid-coder/.artifacts/test/codex/e2e/gate/workflow-allow-nested/20261105T230012Z-242676cd`. It supplied classify_stakeholders outside outputs and misplaced other aggregate fields inside outputs. The active advertised schema permitted the extra field, but Python rejected the unexpected keyword before engine validation.

Regressions were added before production changes: five failed and five passed. After the shared boundary work and the main-run compatibility case, nine of eleven passed. At the start of the final registration implementation, the same two failures were reconfirmed: open schema acceptance and Python keyword error.

The eleven argument regressions now pass through actual production registration and JSON-RPC byte transport, using the existing aggregate candidate workflow and saved malformed-call fixture. They verify schema rejection, no handler invocation and unchanged workflow event bytes on outer rejection, existing engine recovery for malformed inner outputs, and completion after corrected submissions in the same run. They also preserve omitted arguments, metadata, permissive schemas, unknown tools and genuine handler errors.

## Implementation

- SchemaValidatingToolsCallHandler decorates ToolsCallHandling with injected schema lookup, the existing JsonSchemaValidator and a separate rejection formatter. Invalid arguments produce an MCP tool error beginning Rejected:, with errors, expected outer schema and correction guidance. The handler is not invoked; fields are neither discarded nor moved automatically.
- MCPServerFactory wires validation into the shared production dispatcher. The original ToolsCallHandler remains the call-metadata provider.
- ToolMetadataStore is the canonical schema source. Recording, listing and schema reading have narrow interfaces; the combined ToolMetadataStoring contract is retained. Registrar/list consumers depend on their respective capabilities.
- The existing ToolRegistering interface remains unchanged and registers one supplied tool.
- WorkflowToolsRegistering.register_all() is the new whole-set contract. FlowToolRegistration receives ToolRegistering and ToolCallablesBuilding, owns workflow definitions and registers the existing two public tools.
- FlowEngineApplication is a facade: registration.register_all(), then server.run(). Registration failure prevents serving. The factory constructs the collaborators without registering or starting transport.
- The active flow_next outer schema now has additionalProperties=false. Optional outputs/run_id, existing descriptions, registration order, handlers and COMPLETE_FLOW_OUTPUT metadata are preserved.
- All three application constructor call sites were updated: production factory, application unit test and FlowArgumentFixtureFactory. Registration inventory checks moved into a dedicated test; application/factory tests verify behavior and startup ordering without private-field or concrete-type assertions.
- An AST comparison against the original registration body confirmed that the moved body differs only by flow_next's additionalProperties=false entry.

The active schema is in mcp-server/flow_engine/flow_tool_registration.py. Do not edit the unused pipeline registration to change the dedicated endpoint.

## Bounded compatibility amendment

The full offline task caught an unintended startup dependency after introducing shared validation: an unprovisioned-host test failed at apple-build rather than docs. JsonSchemaValidator imported ValidationResult through the broad harness.models compatibility module, which loaded unrelated Pydantic-based workflow models.

The correction was reported before implementation: import the same existing class directly from harness.validation.validation_result. A bare isolated Python probe confirmed that the canonical import succeeds without development dependencies while the compatibility import requires Pydantic. Write review additionally required JsonSchemaValidator to explicitly adopt its existing JsonSchemaValidating protocol; validation logic was not changed.

The original unprovisioned-host assertion was preserved and passes. No runtime dependency was added; jsonschema was already pinned.

## Final validation

Focused regression/compatibility selection: **59 passed**. This includes all eleven argument regressions, registration/application/factory checks, existing validator behavior, release-smoke regressions, transport, tool and error-policy compatibility.

Complete normal `mise run test` passed every group:

| Group | Passed | Subtests | Skipped |
| --- | ---: | ---: | ---: |
| Workflow/flow harness | 1,097 | 151 | 0 |
| Main server | 1,526 | 146 | 4 |
| Test harness/integration/shared | 310 | 28 | 0 |
| Scripts | 252 | 66 | 0 |
| Apple build/skills/version tooling | 297 | 0 | 0 |
| Total | **3,482** | **391** | **4** |

One existing non-fatal pytest assertion-rewrite warning remains for testSupport.harness.session.command_fixture.

Ruff lint and formatting passed across 45 inspected runtime/test/support files. Whitespace checks passed.

Existing copied-package smoke passed with Desktop Python: both clients' eight MCP endpoints, ten hook startups and invalid-config write denial. No plugin release occurred.

Collection-only verification selects exactly four default live cases: legacy/workflow across fixture-1/fixture-2. The existing offline single-write regression passed within the normal harness group.

## Next

This implementation is complete and offline validated in the working tree and copied package. It has not been released or validated through another live model run.

Prior live classification/fixture coverage mismatches, including legacy SRP-3 and aggregate CS-2/ISP coverage, remain separate from this boundary fix. Review their evidence before changing any classification prompt or fixture expectation. Run live cases, stage/commit or release only when separately authorized.
