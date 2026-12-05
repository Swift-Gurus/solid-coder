---
number: SPEC-075
feature: semantic-workspace-context
type: bug
status: in-progress
parent: SPEC-064
blocked-by: []
blocking: []
---

# Swift symbol resolution misses cold-workspace and new-file module context

> Reopened on 2026-10-30. The [repository fallback](#reopened-source-only-provenance-and-repository-fallback) is implemented and validated by 85 focused runtime checks. The [execution plan](resources/ExecutionPlan.md) records source-only overhead (20.61 ms median paired), the later authorized live run that flagged the cast, and the harness identity fix validated by 18 offline checks and saved-run replay. Other live verification failures remain separate; the full suite is not green.

## Description

The production semantic client can query a fresh Swift package before its build graph is ready and receive empty symbol replies. A new unwritten source whose dependencies are in nested support directories can also receive only single-file compiler settings. Both conditions hide valid project declarations and leave review evidence unavailable.

## Steps to Reproduce

1. Run `.venv/bin/python -m pytest tests/mcp-server/source/analysis/test_sourcekit_workspace_resolution.py -q` with installed Swift semantic tooling.
2. The cold-workspace case copies the dedicated two-file Swift package without prebuilding it, opens the primary buffer, and immediately queries the cross-file protocol and member.
3. The unwritten-file case builds the package, removes the primary file, and opens its exact contents as a prospective buffer while supporting declarations remain under `Sources/Support/`.
4. Observe empty symbol lists instead of `Store` and `load()`. The pre-fix run reproduced both failures; the five existing document-client tests passed.
5. A flat sibling-source layout can resolve the new file successfully. The new-file regression deliberately preserves the failing nested-support layout.

## Expected vs Actual

| | Behavior |
|---|---|
| Expected | Supported project context resolves the exact prospective buffer to stable symbol identities and declaration paths, including cold initialization and new files, without writing the target. |
| Actual | Queries can consume incomplete compiler context and return empty results for valid cross-file references. |
| Missing context | Ambiguous targets, excluded files, unsupported build configurations and provider failures retain explicit unavailable evidence. |

## Affected Component

Production source provenance in `mcp-server/source/analysis/provenance/`, including document-session initialization, native compiler options, native cursor decoding, and symbol lookup. The live harness is not the fix boundary.

## Root Cause

The initialization handshake and document-open notification do not establish build-graph readiness. The client exposes symbol lookup immediately and accepts empty replies before complete settings arrive. A separate gap affects an unwritten path that the build system cannot associate with its target: an in-memory document overlay supplies source text but does not supply that target's compiler inputs.

A bounded synchronization request fixes the cold-workspace reproduction. It does not fix the nested-support unwritten-file reproduction. The existing native client successfully resolves that buffer when given real compiler options from its known module and the prospective path as an additional source input.

## Fix Plan

Follow the [execution plan](resources/ExecutionPlan.md) for the implementation sequence, review checkpoints and validation.

### Agreed lifecycle boundary

Use Pydantic models for initialization, document-open and synchronization parameters, including nested capabilities and document fields. Serialize with model_dump(mode="json", by_alias=True) only at RpcExchanging; reuse SourceKitInitialization to decode the response.

SourceKitDocumentFactory.make constructs SourceKitServiceInitializer with the existing bounded process factory, initialization decoder and a typed document-construction callable. The initializer executes startup and readiness; the factory constructs SourceKitDocument and its lazy native dependencies using the active RPC channel. SwiftInspectionSessionFactory constructs SourceKitInspectionSession and InitializingSwiftInspectionParser. Both original parsers receive the same document binding; initialization failure prevents delegation.

The approved construction split delegates initializer construction to SourceKitServiceCreating (SourceKitInitializerFactory) and active-document construction to SourceKitDocumentBuilding (SourceKitQueryDocumentFactory). SourceKitDocumentFactory composes these injected capabilities. Its existing open entry point remains a thin context-construction delegation for demonstrated current consumers; production composition uses make. Keep SemanticDocumentOpening in its canonical module and use deferred type-only imports where needed to avoid circular construction imports.

Keep the existing responsibilities of SourceTypeInspectionOperation visible and stable: prepare the inventory, return early when it is empty, select the language-specific session, process and validate records, and preserve partial results and explicit limitations. The operation receives a parser through its existing language-session contract and does not know the concrete parser decorator or SourceKit initializer.

Decorate SwiftInspectionProvenanceParser through its existing SourceSyntaxParsing contract. On the first parse in a batch, the decorator enters a ready-document context supplied by an injected SourceKit initializer. That runtime service starts the semantic process, completes protocol initialization, opens the exact prospective buffer in memory and synchronizes build-system updates under the existing deadline. The decorator then delegates to the original parser. Later parses reuse the ready service.

Factories construct objects and inject dependencies. Move runtime startup, opening and readiness out of the current SourceKitDocumentFactory.open lifecycle implementation into the initializer service. Do not put the synchronization request in a factory, the operation, the original parser, or the generic RPC channel.

The original parser and its existing value-contract collaborators receive the same session-backed SemanticSymbolLookingUp adapter through construction. After initialization, that adapter forwards to the ready document; the original parser keeps its current input and output contract. A batch-owned runtime context and ExitStack close resources after all inspections or on failure. The decorated parser does not start or stop a process for each record, and no global session is introduced.

### Interfaces and existing code reused

| Boundary | Existing contract / implementation | Use |
|---|---|---|
| Batch parser | SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance] | Both the original parser and decorator implement this interface; the operation calls parse without knowing the concrete implementation. |
| Language-selected batch scope | SemanticDocumentOpening[SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance]] | Preserve the operation's existing open/close scope and language selection. The yielded parser can be decorated. |
| Ready document initializer | SemanticDocumentOpening[SemanticSymbolLookingUp] | Reuse this context-manager contract for the runtime initializer, whose yielded service is initialized, buffer-open and ready. |
| Parser's document dependency | SemanticSymbolLookingUp | Reuse lookup and return_type through a shared session-backed adapter; do not add transport or startup details to the provenance parser. |
| Process and transport | BoundedRpcProcessFactory, RpcExchanging, StdioRpcChannel | Reuse owned-process cleanup, framing, request correlation and bounded response waiting. |
| Parsing and evidence | SwiftInspectionProvenanceParser, SwiftValueContractParser, SourceKitSymbolResolutionParser and existing ownership resolvers | Delegate original semantic interpretation and evidence policy without duplicating them in the decorator. |
| Typed boundaries | StructuredModelDecoding, PydanticModelDecoder, RepositorySourceSnapshot, SourceKitCompilerOptions, SourceKitSymbol and NativeSourceKitCursorInfo | Reuse validation, exact snapshot data, compiler settings and symbol records. |
| Optional SwiftPM metadata extension | SubprocessJsonRunning / SubprocessJsonRunner and TimeMeasuring / MonotonicTimer | Inject existing execution, JSON and clock capabilities into the metadata reader. Target selection remains separate from I/O. |
| Native provider | NativeSourceKitDocumentFactory, NativeSourceKitDocument, NativeSourceKitReturnTypeParser and ExitStack | Reuse the native in-memory overlay and cursor operations, sharing an owned document where identifier and return-contract queries need it. |

The decorator, runtime initializer and session-backed adapter are implemented and wired through the existing ready-document contract. No new operation-facing parser interface is required. The earlier RPC-decorator and operation-orchestrator alternatives are superseded.

### Separate unwritten-file context extension

Readiness does not alone establish the module context of every new file. Keep this extension distinct from the initialization correction: for a supported unwritten SwiftPM source, establish one owning target from package metadata, respect explicit sources and exclusions, obtain actual compiler settings from a confirmed member and validate module identity. The recovery decorator uses those settings through the existing native overlay for the same prospective snapshot. Unsupported or ambiguous context stays unavailable. Typed metadata respects explicit sources, exclusions and pluginUsages; targets with resources or plugins are conservatively unsupported.

Extend existing typed native cursor decoding for symbol categories as needed. Repository containment and exclusion policy continue to determine ownership. Compiler context is not a replacement ownership policy. Existing standalone and registered-file lookups retain their provider behavior and lazy native-worker behavior.

Synchronization waits for build-system metadata; it does not request an app build, full background indexing or a fixed delay. SwiftPM may evaluate its manifest while preparing metadata. No proposed primary source is written to disk.

## Diagrams

### Where the production path starts

The entry point is a proposed source write before saving. Default live gate tests invoke the same hook with an isolated fixture project. The flow below is flow-engine mode; legacy review follows its separate route.

```mermaid
flowchart TD
    Write["Agent proposes a source write or edit"] --> Hook["Pre-write hook evaluates review eligibility"]
    Hook --> Mode{"Configured health-check mode"}
    Mode -->|legacy| Legacy["Separate legacy health-check route"]
    Mode -->|workflow| Flow["Start solid-gate-on-write and aggregate file review"]
    Flow --> LSP["Applicable LSP rule requests source.resolve_type_inspections"]
    LSP --> Prepare["SourceTypeInspectionOperation prepares the inspection inventory"]
    Prepare --> Found{"Any inspections?"}
    Found -->|No| Empty["Return facts without starting SourceKit"]
    Found -->|Yes| Batch["Enter language-selected batch scope"]
    Batch --> Parse["Call the injected parser interface"]
    Parse --> Decorator["Proposed initializing parser decorator"]
    Decorator --> Ready["Initialize service on first parse; reuse it for later records"]
    Ready --> Original["Original provenance parser resolves evidence"]
    Original --> Records["Operation validates records and preserves partial failures"]
    Records --> Close["Close batch scope and owned semantic resources"]
    Close --> Review["Continue classification and deterministic scoring"]
    Empty --> Review
    Review --> Gate["Completed review returns findings to the write gate"]
    Legacy --> Gate
```

SourceKit starts at the decorator's first parse, through the initializer service. The operation still performs preparation before deciding whether to enter any semantic batch. A semantic session is a local tooling process, not another LLM agent session.

### Interfaces and dependency injection

```mermaid
flowchart TD
    Factory["Composition factories: construct and inject"] -.-> Decorator["Proposed initializing parser decorator"]
    Operation["SourceTypeInspectionOperation"] --> BatchContract["Existing language-selected batch/session interface"]
    BatchContract --> ParserContract["Existing SourceSyntaxParsing interface"]
    Decorator -.->|implements| ParserContract
    Decorator --> InitializerContract["Existing SemanticDocumentOpening of SemanticSymbolLookingUp"]
    InitializerContract --> Initializer["Proposed SourceKit runtime initializer"]
    Decorator --> Original["Original SwiftInspectionProvenanceParser"]
    Original -.->|implements| ParserContract
    Original --> DocumentContract["Existing SemanticSymbolLookingUp interface"]
    DocumentContract --> Adapter["Proposed shared session-backed document adapter"]
    Initializer --> Adapter
    Scope["Runtime batch scope and ExitStack"] --> Cleanup["Close initialized resources on completion or failure"]
```

The operation depends on interfaces. It neither constructs nor names the concrete decorator. Factories do not execute initialization or parser orchestration.

### First parse and subsequent records

```mermaid
sequenceDiagram
    participant Operation as SourceTypeInspectionOperation
    participant Decorator as Injected parser decorator
    participant Initializer as SourceKit initializer service
    participant SK as SourceKit-LSP / build system
    participant Parser as Original provenance parser
    participant Document as Shared document adapter
    Operation->>Operation: Prepare inspections and select language
    Note over Operation: Empty inventory returns without SourceKit
    Operation->>Decorator: parse(first inspection) through parser interface
    Decorator->>Initializer: Enter ready-document context in batch scope
    Initializer->>SK: Start, initialize protocol, open exact buffer in memory
    Initializer->>SK: Synchronize build-system updates within deadline
    SK-->>Initializer: Ready service and compiler context
    Initializer-->>Decorator: Ready service available through shared document adapter
    Decorator->>Parser: parse(first inspection)
    Parser->>Document: lookup / return_type
    Document->>SK: Semantic queries
    Parser-->>Operation: Provenance record through decorator
    loop Remaining inspections
        Operation->>Decorator: parse(next inspection)
        Decorator->>Parser: Delegate using the same initialized service
        Parser-->>Operation: Provenance record
    end
    Operation->>Operation: Exit batch scope
    Note over Initializer,SK: ExitStack closes owned contexts on success or failure
```

The focused document-client regressions now pass against the implementation without a hook, workflow or model. Decorated-parser coverage verifies initialization, lifecycle behavior and recovered Store contract ownership. Symbol and return-contract queries share one native worker. Metadata failures remain unavailable, and unsupported plugin metadata is preserved rather than silently ignored.

## Test Plan

- Through the parser interface, a first parse initializes and opens the ready service before delegation; later parses in the same batch reuse it. The original parser is never called after initialization failure.
- Empty inspection inventories start no semantic process. Batch exit closes owned resources after success, parse failure, initialization failure and timeout.
- Factories construct dependencies; the operation retains its existing preparation, language selection, validation and partial-result behavior without concrete decorator or initializer dependencies.
- The existing cold-workspace regression resolves the expected cross-file names and declaration paths without prebuilding or sleeping.
- The existing unwritten-file regression resolves nested support declarations and keeps the prospective path absent before, during and after the session.
- Composed provenance verifies symbol categories and developer ownership from actual declaration paths.
- Explicit target sources, exclusions and ambiguous or unsupported target context do not silently select another module.
- Existing standalone overlays, lazy return-contract queries, provider failures and owned-process cleanup remain covered by the current tests.
- Fresh isolated interpreters import the subprocess adapter and JSON runner without preloading hook_utils. Reuse JsonLoading/JsonLoader through the approved backward-compatible constructor dependency; retain existing success and error behavior.
- Repeat offline timing samples against the implementation, including one-process normal sessions and the additional native worker only when module overlay context is needed.

## Definition of Done — prior initialization/SwiftPM phase (historical)

- [x] Both focused regressions pass against production code.
- [x] The injected parser decorator is the agreed initialization boundary; the operation knows only its existing interfaces.
- [x] Factories construct dependencies, and the original parser performs no service startup.
- [x] Initialization occurs once per batch; cleanup remains owned by the runtime batch scope.
- [x] Symbol kinds, declaration identities and ownership remain evidence-backed.
- [x] Prospective source is never written to disk.
- [x] No fixed sleeps, per-symbol process creation or unbounded retries are introduced.
- [x] Existing semantic tests and relevant offline tests pass.
- [x] Measured added semantic-session cost stays below the user's acceptable 2–3 second range on the measured fixture.
- [x] Actual implementation timing and limitations are recorded; no full-review or model-token claims are inferred from offline timings.

## Measurement Before Implementation

Five alternating baseline/candidate samples per scenario; 20 lookups per session; setup/build excluded; OS and toolchain caches are warm. Candidate measurements use runtime-only overrides, including real SwiftPM metadata requests for the unwritten case. They are mechanism measurements, not a completed production implementation benchmark.

| Scenario | Baseline median | Candidate median | Added time | First-pair correctness |
|---|---:|---:|---:|---|
| Standalone overlay | 91 ms | 93 ms | 2 ms | 5/5 -> 5/5 |
| Cold package | 466 ms | 621 ms | 155 ms | 0/5 -> 5/5 |
| Ready package | 444 ms | 439 ms | -5 ms (sample variation) | 5/5 -> 5/5 |
| Unwritten nested source | 462 ms | 860 ms | 398 ms | 0/5 -> 5/5 |

The unwritten candidate spends a median 338 ms obtaining module context and 84 ms opening the native worker. Normal sessions use one process; the module-overlay candidate uses two. The full 40-sample record is in the configured ignored artifact directory at `.solid-coder/.artifacts/test/semantic-context-measurement/baseline-candidate.json`. These measurements contain no live model runs and do not measure full-review latency.


## Implemented Measurements — 2026-10-30

Five fresh workspaces per scenario; OS/toolchain caches warm. Timings include session opening, twenty symbol lookups or twenty composed provenance parses, and cleanup. Fixture copying, explicit control builds, source-inventory preparation and Python import startup are excluded. Tests and benchmarks did not run concurrently. In the composed case, the query/parse phase includes lazy initialization during the first parse; entering the batch scope alone starts no semantic process.

| Scenario | Median total | Observed total range | Median query/parse phase | Semantic workers | Client-started processes |
|---|---:|---:|---:|---:|---:|
| Standalone overlay | 90 ms | 88–92 ms | 21 ms | 1 | 1 |
| Cold package | 595 ms | 594–654 ms | 38 ms | 1 | 1 |
| Ready package | 421 ms | 419–430 ms | 35 ms | 1 | 1 |
| Unwritten nested source | 890 ms | 883–903 ms | 501 ms | 2 | 5 |
| Composed Store parser, unwritten source | 1119 ms | 1115–1143 ms | 1113 ms | 2 | 5 |

Every document session resolved its first contract/member pair correctly (5/5 per scenario); every composed session verified all twenty provenance records and developer contract ownership (5/5 sessions). Paths for unwritten-source scenarios remained absent. The unwritten scenarios use one LSP process and one shared native worker, plus two SwiftPM metadata commands and one toolchain-library lookup process. Counts cover client-started processes; descendants created internally by Swift tooling are not enumerated. Historical worker counts above exclude those helper processes.

The cold and unwritten historical failing baseline medians were 466 ms and 462 ms; implemented totals are approximately 129 ms and 428 ms higher. Those baselines failed resolution, so this is not a comparison of equivalent successful workloads. All measured totals, including twenty composed parses, stayed below 1.15 seconds on this fixture, within the user's accepted added-cost range of 2–3 seconds. Large or unsupported projects are not covered by that measurement.

Raw implemented samples: `.solid-coder/.artifacts/test/semantic-context-measurement/implemented.json`. These are offline semantic-session measurements, not full-review latency or model-token measurements. No live model tests ran.


## Offline Validation Before Reopening — 2026-10-30

`.venv/bin/python -m pytest tests -q --tb=short` completed after the approved JSON-loader and canonical-import correction: **3353 passed, 4 skipped, 375 subtests passed**, in 175.56 seconds. The fresh-interpreter regression covers both subprocess boundary modules before hook_utils has loaded; existing subprocess success, invalid-JSON and nonzero-exit behavior also passes. No live flags or model profiles were supplied.

The original type-inspection parser, operation behavior, workflow prompts and scoring remain unchanged. Supported SwiftPM module recovery and installed-toolchain synchronization are covered; ambiguous targets, explicit exclusions, unsupported resource/plugin contexts and unavailable metadata retain conservative unavailable evidence. The configured fixture exclusion is `testSupport/**/fixtures/**`; runtime and support implementation code remain subject to write review.


## Reopened: source-only provenance and repository fallback

This section is the current fix scope. Initialization, supported SwiftPM recovery and the earlier offline measurements remain historical work. The fallback below is implemented and passes the original source-only offline reproduction. Fixture parity and full review coverage remain separate [SPEC-076](../../../SPEC-076-live-fixture-parity-and-full-review-coverage/SPEC-076.spec) work; no live gate comparison was rerun.

### Remaining reproduction and observed evidence

1. Stage the existing live fixture-1 through the shared gate harness, including its six supporting Swift files. The selected ReviewTarget.swift remains an unwritten prospective buffer.
2. Resolve the inspection at line 63: `store as? MemoryCatalogStore`. The buffer explicitly declares `store: any CatalogStoring`; CatalogStoring and MemoryCatalogStore exist in the staged repository.
3. In the aggregate live audit, value, contract and destination each remain unresolved, ownership is unknown and verified is false. The classification step therefore skips this inspection.
4. An offline reproduction of the saved live input returns compiler settings labeled `normal` for both the prospective file and a supporting file, but each argument list contains only its SDK and that individual file. All three primary lookup results are empty.
5. SourceKitCompilerContextParser currently returns immediately for `normal` settings. This label does not prove cross-file module context, and the implemented SwiftPM recovery does not establish source ownership in this source-only case.

The live evidence is under the ignored artifact directory `.solid-coder/.artifacts/test/codex/e2e/gate/workflow-deny-nested/20261030T133451Z-0cfb1675/`. Tests must reuse permanent fixture inputs and staging services rather than depend on that local run artifact.

Expected correction: resolve adequate, context-consistent repository declaration facts without requiring Package.swift or writing the prospective target. Finding a name candidate alone must not establish a compiler binding or automatically produce a violation.

### Current fix boundary

Use SourceKit when it supplies supported evidence, then fall back to bounded repository discovery for missing roles. Package.swift remains an optional project-context source, not an eligibility requirement. Adding Xcode/BSP integrations or redesigning build-system discovery is separate work and is not a prerequisite for this repository fallback.

SourceKit supplies binding identity, declaration location, category and SDK evidence. Repository containment and configured exclusions determine source ownership. The LLM still classifies abstraction bypass, external narrowing, non-behavioral inspection or inability to verify; YAML retains scoring authority. This fix does not make every owned type inspection a violation or alter severity thresholds.

### Approved fallback-decorator composition

Proposed collaborators:

| Collaborator | Responsibility |
|---|---|
| RepositoryFallbackInspectionParser | Outer decorator: try the semantic parser, preserve its evidence, and request repository enrichment only for unresolved roles. Normalize recognized provider unavailability without swallowing programming or input-validation errors. |
| Existing InitializingSwiftInspectionParser | Inner decorator: initialize/reuse the SourceKit batch session before delegating to the existing semantic parser. |
| Existing SwiftInspectionProvenanceParser | Obtain semantic value, contract and destination evidence; perform no repository searching. |
| RepositoryInspectionProvenanceParser | Enrich missing roles using authoritative source context, existing bounded search, candidate reading, syntax analysis and ownership policy. Perform no SourceKit lifecycle work or rule classification. |
| Existing composition factories | Construct and inject collaborators, preserving the operation-facing batch/session interface. |

The outer decorator implements the existing `SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance]` contract. The enrichment stage implements `SourceSyntaxParsing[SourceTypeInspectionProvenance, SourceTypeInspectionProvenance]`. No new operation-facing interface or generic handler framework is required.

Initialization stays inside the primary branch so a recognized initialization failure can reach repository fallback. Record a session-wide startup failure once for the batch rather than repeatedly starting SourceKit for later inspections. Resource cleanup remains batch-owned through the existing context managers and ExitStack.

```mermaid
flowchart TD
    Operation["Existing operation and language-selected batch"] --> Fallback["Proposed repository-fallback decorator"]
    Fallback --> Initializing["Existing initializing decorator"]
    Initializing --> Semantic["Existing Swift provenance parser"]
    Semantic --> Result{"Required roles established?"}
    Result -->|Yes| Final["Final provenance with evidence origins"]
    Result -->|Missing roles| Repository["Proposed repository enrichment"]
    Initializing -->|Recognized service unavailable| Repository
    Repository --> Search["Existing bounded search, candidate reading and syntax analysis"]
    Search --> Ownership["Existing repository ownership policy"]
    Ownership --> Final
    Final --> Classification["LLM classifies purpose; YAML scores"]
```

### Evidence and merge contract

- Preserve successful SourceKit declarations and SDK evidence. Fill only unresolved roles; do not replace a semantic ambiguity with a convenient repository match.
- Preserve inspection identity, source ordering and exact snapshot identity. Resolve local binding context and explicit annotations before associating searched type declarations with that inspection.
- Reuse the underlying search/analysis services used by SourceDeclarationDiscoveryOperation. Its existing public input requires a prepared declaration target; it is not already an arbitrary-symbol lookup API.
- SourceReferenceCandidateResolver deliberately reports a unique name match as a candidate. Keep candidate discovery distinct from adequate source-backed evidence; ambiguous, unsupported or context-inconsistent references remain unresolved.
- Record each role's evidence origin and actual declaration identity/location. Reuse SourceUnitIdentity for repository evidence; do not fabricate a SourceKit USR or present source discovery as compiler verification.
- Review a minimal typed extension to the existing resolution/provenance models before production edits. Preserve existing semantic variants and consumers; audit consumers that currently assume every resolved role exposes a semantic symbol_id.
- Treat verified as provider-independent sufficiency for the required classification facts only when those facts are established. A search hit alone is insufficient. Preserve unknown ownership on misses and the existing excluded/external distinctions.
- Retain unsuccessful provider-attempt diagnostics separately from remaining blocking limitations. A resolved fallback must not remain unavailable solely because SourceKit failed first; unresolved roles must retain their reasons.
- Preserve prospective-sibling safety: never verify a pending sibling from stale on-disk content. Evidence from an authoritative supplied snapshot must retain its identity/hash; review compatibility with the existing operation guard before implementation rather than silently relaxing it.
- Render only selected source facts and locations needed by the classifier. Keep classification prompts and scoring policy stable; any required eligibility/evidence-consumer changes must be shown in the implementation draft.

### Reuse audit and remaining interfaces — 2026-10-30

Local code search and implementation inspection used the action synonyms below. The implemented interfaces follow this audit, with the reviewed narrow lookup and parameter-name adaptations recorded below. Reuse is conditional on the actual input contract, not a similar class name. Paths in this section are repository-relative.

| Action / search synonyms | Existing implementation to reuse | Decision / limit |
|---|---|---|
| Route: fallback, recover, delegate | `mcp-server/source/analysis/provenance/session/recovering_sourcekit_document.py` | Reuse its two-provider decorator pattern, not its byte-offset/symbol-list implementation as a whole-record fallback. |
| Initialize: initialize, prepare, reuse | InitializingSwiftInspectionParser, SourceKitInspectionSession, SourceKitServiceInitializer | Reuse current lifecycle composition. Adapt the existing batch session to remember recognized startup failure; no second session manager. NativeSourceKitReturnTypeParser has a failure-cache pattern, but its return-contract logic is not a reusable general wrapper. |
| Locate: search, discover, locate | SourceSearchOperation / SourceSearchOperationFactory and existing SourceSearchInput/Output | Reuse bounded candidate discovery. ExactSourceSearchEvidenceResolver searches content for sources without named frontmatter, but uses metadata for named-frontmatter units. Misses and bounded/truncated results cannot prove absence. |
| Read: read, load, snapshot | ReadSourceCandidatesOperation, ProposedCandidateSourceResolver, VerifiedCandidateSourceResolver | Reuse root confinement, source-origin selection, hashes and bounded reads. No additional repository file reader. |
| Analyze: parse, analyze, extract | SourceCandidateAnalysisOperation, SourceAnalysisOperationFactory and existing candidate visitor | Reuse analysis of authoritative context and read candidates, retaining diagnostics. Batch-local reuse must key on source identity/hash and query; no global cache. |
| Associate: bind, match, resolve | SourceReferenceCandidateResolver, SwiftBindingAnnotationParser, TreeSitterSwiftBindingNamesParser, TreeSitterSwiftMemberNamesParser, TreeSitterSwiftScopeParser | Reuse candidate matching, binding-name extraction, annotation extraction and scope facts. None inspected supplies a complete expression-to-binding resolver. Annotation extraction requires the declaration offset; a unique type-name candidate is not a proven binding. |
| Attribute: ownership, provenance, origin | SourceDeclarationOwnershipResolver and SourceSymbolOwnershipResolver | Adapt typed dispatch/input for repository evidence; retain the same canonical-root and exclusion policy. SourceCandidateOrigin means proposed/repository text, not semantic/repository proof. |
| Combine: merge, enrich, preserve | SourceTypeInspectionProvenance and its separate role fields | Reuse the record shape. Filling only eligible missing roles, preserving primary evidence and separating attempt diagnostics is new behavior. |
| Construct: compose, construct, inject | SwiftInspectionSessionFactory and SourceTypeInspectionOperationFactory | Adapt existing composition. Keep factories free of runtime search/startup orchestration. SourceTypeInspectionOperation continues calling its existing parser/session interfaces. |

The existing SourceDeclarationDiscoveryOperation requires a prepared SourceSearchTarget. Do not fabricate a target to use it as arbitrary-name lookup; compose its underlying search/read/analysis capabilities. Do not reuse unrelated LLM-session retry or scoring-chain classes for source-provider routing.

#### Remaining executable classes and dependencies

Three concrete parsers are implemented. All use the existing SourceSyntaxParsing protocol; no new generic chain, operation-facing protocol, search service, file reader, ownership policy or lifecycle service was added. Signatures below show current interface dependencies; bodies and imports are omitted deliberately.

```python
class RepositoryFallbackInspectionParser(
    SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance]
):
    def __init__(
        self,
        primary: SourceSyntaxParsing[
            SourceTypeInspection, SourceTypeInspectionProvenance
        ],
        repository: SourceSyntaxParsing[
            SourceTypeInspectionProvenance, SourceTypeInspectionProvenance
        ],
        unresolved: SourceSymbolOwnershipResolving[SourceUnresolvedSymbol],
        project_root: Path,
        recoverable_errors: tuple[type[Exception], ...],
    ) -> None: ...

    def parse(self, source: SourceTypeInspection) -> SourceTypeInspectionProvenance: ...


class RepositoryInspectionProvenanceParser(
    SourceSyntaxParsing[SourceTypeInspectionProvenance, SourceTypeInspectionProvenance]
):
    def __init__(
        self,
        snapshot: RepositorySourceSnapshot,
        project_root: Path,
        bindings: SourceSyntaxParsing[SourceTypeInspection, Node | None],
        annotations: SourceSyntaxParsing[int, Node | None],
        positions: SourceSyntaxParsing[Node, int | None],
        spans: SourceSyntaxParsing[Node, SourceLineRange],
        search: OperationHandling[SourceSearchInput, SourceSearchOutput],
        analyses: OperationHandling[ReadSourceCandidatesInput, SourceCandidateAnalyses],
        references: SourceReferenceCandidateResolving,
        ownership: SourceSymbolOwnershipResolving[SourceSymbolResolution],
        hasher: ContentHashing,
        max_candidates: int,
        max_bytes_per_candidate: int,
    ) -> None: ...

    def parse(
        self, source: SourceTypeInspectionProvenance
    ) -> SourceTypeInspectionProvenance: ...


class SwiftInspectionBindingParser(
    SourceSyntaxParsing[SourceTypeInspection, Node | None]
):
    def __init__(
        self,
        lookup: Callable[[int, int], Node | None],
        names: SourceSyntaxParsing[Node, list[Node]],
        scopes: SourceSyntaxParsing[Node, list[SourceScope]],
    ) -> None: ...

    def parse(self, source: SourceTypeInspection) -> Node | None: ...
```

- **Outer decorator:** calls the primary first; returns complete primary records without searching. On eligible unresolved roles it delegates enrichment. On explicitly recognized provider unavailability it constructs unresolved roles through the existing ownership interface, then delegates. It owns routing/attempt accounting, not declaration search or process lifecycle. Semantic ambiguity is not eligible for replacement.
- **Repository parser:** bridges inspection roles to source facts using the exact snapshot, selected binding/annotation, bounded discovery, candidate analyses and existing ownership. It owns role enrichment and conservative merge decisions, not a second Swift parser. `SourceSearchContext(sources=[snapshot])` supplies the authoritative primary to both existing operation inputs. Other known files remain repository baseline; the current session interface does not carry all prospective sibling snapshots.
- **Binding parser:** locates the supported operand's binding-name node through an injected lookup callable from the already-parsed primary tree. It reuses name/scope primitives and respects nearest-scope visibility. The existing TreeSitterSwiftMemberNamesParser was extended to select a parameter's internal name, avoiding another name-selection class. Ambiguous or unsupported associations remain unresolved; inferred contracts are not guessed. Unsupported closure/control-flow binding contexts remain conservative. It does not search the repository or classify a violation.
- **Failure boundary:** the audited allowlist is `(OSError,)`: process launch uses OS failures, and StdioRpcChannel raises TimeoutError/ConnectionError, both OSError subclasses. SourceKitInspectionSession caches recognized initialization failure; query failure is routed by the outer decorator. ValueError, FlowValidationError and unrelated exceptions are not blanket-recovered. Existing batch cleanup is retained.

Search and analysis execute through existing OperationHandling-shaped interfaces; SourceCandidateAnalysisOperation already owns candidate reading. The repository parser therefore does not receive a redundant reader dependency. Bounds use existing input-model validation. Reuse exact source token/reference parsing where applicable; the action-search synonyms above must never become fuzzy type-name matching rules.

#### Minimal typed evidence adaptation

The existing discriminated SourceSymbolResolution union now includes SourceRepositoryDeclarationSymbol:

```python
class SourceRepositoryDeclarationSymbol(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["repository_declaration"] = "repository_declaration"
    identity: SourceUnitIdentity
    declaration_path: Path
    content_sha256: str
    span: SourceLineRange
```

The implementation reuses SourceDeclarationSymbol.validate_absolute_path through Pydantic AfterValidator, and validates the SHA-256 shape. Source hashes use the injected existing ContentHashing/Sha256ContentHasher. Declaration identity comes from analyzed source or the exact located binding, not a guessed filename; no symbol_id is manufactured. Existing semantic/SDK/unresolved variants remain intact. The discriminator identifies repository evidence without repurposing SourceCandidateOrigin or introducing another provider enum.

Add `attempt_diagnostics: list[str]` with an empty default to SourceTypeInspectionProvenance for unsuccessful primary attempts. Retain `limitations` for facts still unavailable after fallback. Binding/annotation association must remain auditable through the inspection, exact input snapshot and role reason, alongside the selected declaration location/hash. No generic diagnostic framework is proposed.

Adapt SourceDeclarationOwnershipResolver's accepted declaration union and SourceSymbolOwnershipResolver's dispatch to include the new variant, retaining the same path policy. Inspect renderers, persisted/replayed records, eligibility checks and any symbol_id assumptions before changing them. A repository candidate cannot become `verified=True` until the required association and ownership facts are established.

#### Construction and safety

SwiftInspectionSessionFactory parses the primary tree once, constructs the existing name/scope/annotation/position/span primitives, and injects the tree's lookup callable into SwiftInspectionBindingParser. It composes existing search, candidate-read/analysis, reference matching, ownership and hashing capabilities, yielding RepositoryFallbackInspectionParser around InitializingSwiftInspectionParser around SwiftInspectionProvenanceParser. SourceTypeInspectionOperation retains its parser interface and batch cleanup. Its pending-sibling rejection now also retains attempt_diagnostics.

SourceRelationshipKind.TYPE_REFERENCE represents these authored references without mislabeling them as inheritance or extension targets. Qualified/compound references, ambiguous candidates, partial analyses and exhausted candidate bounds cannot establish repository proof. The metadata-search contract remains unchanged. Query analyses are reused within one parser instance tied to a fixed primary snapshot/root. Existing repository search requires a Git root; the offline staging helper now initializes it through GitWorkingTreeFixture, just as the live harness does. Package.swift remains unnecessary.

### Implemented offline checkpoint — 2026-10-30

- **85 passed in 4.91 seconds** across the focused fallback, semantic, lifecycle, ownership, relationship and candidate-read checks. This is suite elapsed time, not a fallback latency benchmark.
- The 14 fallback regressions include the original source-only cast, empty replies, unavailable startup reuse, partial SDK preservation, identity/hash/location evidence and typed JSON round-trip, shadowing, metadata misses, ambiguity and missing facts.
- One implementation-review regression reproduced an incorrect developer classification for Foundation.URLResponse when a repository URLResponse also exists. The repository annotation path now rejects qualification rather than using only the semantic position parser's last identifier.
- The final combined run was outside the sandbox: inside it, SourceKit reports `SOURCEKITD FATAL ERROR: Service is invalid`. The 12 existing real semantic integration tests passed outside the sandbox without weakening compiler-identity assertions. Repository fallback also recovered the supported source-only case in the restricted run.
- No classifier prompts, renderer wording, scoring, workflows or review configuration changed. No live model tests ran. Dedicated fallback latency/search-count measurements are recorded in the execution plan; live validation remains separate.

Keep the current prospective-sibling guard conservative: a disk-backed candidate for another pending source cannot verify that pending source. The draft above does not pass all sibling snapshots into sessions or add multi-buffer overlays. If supporting authoritative sibling fallback is required, present the context-interface and guard changes separately before implementation; do not claim hashes alone bypass the current guard.

### Next execution and regression gates

The [execution plan](resources/ExecutionPlan.md) now prioritizes this remaining failure. Before production edits, show the concrete file/type map, evidence-model change, provider failure contract and consumer compatibility impact.

Focused regressions must prove: primary success skips repository search; partial evidence is preserved while missing roles are enriched; recognized SourceKit unavailability falls back with one failed startup attempt per batch; the original source-only fixture establishes the relevant owned declarations without Package.swift or a target disk write; missing/ambiguous repository candidates remain unresolved. Preserve existing semantic/SDK evidence, ownership exclusions and pending-buffer safety checks. Use the original failure and focused routing tests rather than an expanding catalog of unrelated examples.

## Definition of Done

- [x] The original source-only live-fixture reproduction has adequate source-backed provenance without Package.swift, with the prospective target absent (offline reproduction).
- [x] The outer fallback and inner initialization decorators are wired through the existing parser/session contracts; the operation does not orchestrate either concrete implementation.
- [x] Repository search is bounded, uses authoritative source context and existing discovery/analysis services, and does not run when primary evidence is sufficient.
- [x] Partial semantic/SDK evidence is retained; ambiguous or missing repository evidence does not become guessed ownership.
- [x] Typed evidence distinguishes repository declaration identity from compiler symbol identity, and affected readers/renderers preserve that distinction.
- [x] Startup failure is handled once per batch, successful resources are cleaned up and remaining limitations stay auditable.
- [x] Focused regressions and relevant offline tests pass; existing lifecycle, semantic and prospective-buffer safeguards remain intact.
- [x] Added fallback cost is measured on the original reproduction: 20.61 ms median paired overhead across seven pairs; fixture coverage and general build-system integration remain separate work.
- [ ] Any live validation is explicitly authorized and reports unresolved evidence and harness failures independently of the final gate decision.

