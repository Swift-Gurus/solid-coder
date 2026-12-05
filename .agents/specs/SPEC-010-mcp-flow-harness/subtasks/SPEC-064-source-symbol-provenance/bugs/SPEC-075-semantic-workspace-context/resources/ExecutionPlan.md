# SPEC-075 execution plan: semantic-first repository fallback

## Status — 2026-10-30

Repository fallback is implemented after the user authorized production work. The focused runtime checks passed 85 tests in 4.91 seconds, including 14 fallback regressions. Original-fixture latency and search/read counts are recorded below. A later authorized four-case Codex live run resolved and flagged the original cast; its verification failures and the subsequent harness identity fix are recorded in the follow-up checkpoint. No additional live rerun was needed to verify the harness fix against saved evidence.

Fixture functionality parity and review coverage belong to [SPEC-076](../../../../SPEC-076-live-fixture-parity-and-full-review-coverage/SPEC-076.spec). General Xcode/BSP integration is a separate concern. Package.swift is not required for repository ownership discovery.

## Approved call boundary

```text
SourceTypeInspectionOperation
  → RepositoryFallbackInspectionParser                  [implemented]
      primary:
        InitializingSwiftInspectionParser               [existing]
          → SwiftInspectionProvenanceParser             [existing]
      missing roles:
        RepositoryInspectionProvenanceParser             [implemented]
  → provenance with evidence origins
  → existing LLM purpose classification and YAML scoring
```

- Outer parser: existing SourceSyntaxParsing[SourceTypeInspection, SourceTypeInspectionProvenance].
- Repository enrichment: existing SourceSyntaxParsing[SourceTypeInspectionProvenance, SourceTypeInspectionProvenance].
- Keep initialization inside the primary branch so recognized initialization failure can fall back.
- Keep the operation's preparation, empty-inventory bypass, language selection, record validation and partial-result behavior.
- Keep lifecycle ownership in the batch scope. Factories construct and inject; the original semantic parser does not search repositories.
- Preserve successful primary roles. Enrich unresolved roles only; do not override semantic ambiguity or SDK proof with a name search.
- A unique discovery candidate alone is not a compiler binding. Require source context adequate to associate a declaration with the inspected reference, and label repository evidence explicitly.
- Remember a failed SourceKit startup for the batch. Keep failed-attempt diagnostics separate from unresolved final limitations.
- Preserve authoritative snapshot identity and prospective-sibling safety. Never silently validate pending content from stale disk evidence.

## Existing capabilities to reuse

| Need | Existing boundary or component |
|---|---|
| Typed parser contracts | SourceSyntaxParsing, SourceTypeInspection, SourceTypeInspectionProvenance |
| Primary initialization and parsing | InitializingSwiftInspectionParser, SourceKitInspectionSession, SourceKitServiceInitializer, SwiftInspectionProvenanceParser |
| Bounded repository queries | SourceSearchOperationFactory and existing typed search/query/context models |
| Candidate content and analysis | ReadSourceCandidatesOperationFactory, SourceCandidateAnalysisOperation, SourceAnalysisOperationFactory |
| Declaration candidate matching | SourceReferenceCandidateResolver and existing declaration/relationship models |
| Source identity | RepositorySourceSnapshot and SourceUnitIdentity |
| Ownership | SourceDeclarationOwnershipResolver, SourceSymbolOwnershipResolver and configured exclusion policy |
| Construction and cleanup | Existing Swift session/operation factories, context-manager batch boundary and ExitStack |

Reuse underlying discovery components rather than assuming source.discover_declaration already accepts arbitrary type names. It currently requires a prepared declaration target.

## Ordered work and review checkpoints

The [spec's reuse audit and interface drafts](../SPEC-075.spec#reuse-audit-and-remaining-interfaces--2026-10-30) are the construction baseline. They distinguish inspected reuse from proposed adaptations; no implementation is authorized by documenting a signature.

| Work item | Reuse / adaptation | Actually new |
|---|---|---|
| Semantic branch | Existing initializer, semantic parser, session, context managers and ExitStack; add recognized startup-failure memory to the existing session | No replacement lifecycle class |
| Repository infrastructure | Existing bounded SourceSearchOperation, origin/hash-aware candidate readers, SourceCandidateAnalysisOperation and relationship matching | No new search/read/analyzer service |
| Local association | Existing tree, binding/member-name extraction, scope facts and SwiftBindingAnnotationParser | SwiftInspectionBindingParser: supported operand to visible declaration node, or unresolved |
| Role enrichment | Existing typed search/analysis/ownership interfaces | RepositoryInspectionProvenanceParser: connect source facts to unresolved inspection roles |
| Provider routing | Existing SourceSyntaxParsing interface and recovering-document decorator pattern | RepositoryFallbackInspectionParser: primary-first routing and recognized failure fallback |
| Evidence | Existing SourceUnitIdentity, snapshot hash, SourceLineRange and provenance records | SourceRepositoryDeclarationSymbol variant; default-empty attempt_diagnostics field |
| Ownership / consumers | Adapt existing declaration ownership dispatch, render/replay/eligibility consumers as required | No duplicate ownership resolver or generic evidence framework |
| Construction | Adapt existing session/operation factories to inject existing operations and the three new parsers | No additional construction framework |

Resolve these concrete interface details at checkpoint 1: audited provider exception allowlist; typed ownership-union adaptation; binding visibility/shadowing subset; evidence rendering/eligibility consumers; injection of existing search/analysis operations without circular construction dependencies. The operation-facing session contract remains unchanged. Preserve the current pending-sibling guard; expanding authoritative sibling context is a separate design decision.

1. **Concrete design review before production writes.** Present the proposed files/types, the minimal typed repository-evidence variant/origin fields, classification-eligibility meaning, known-provider failure handling and all affected consumers. In particular, inspect assumptions about symbol_id and the prospective-sibling guard. Do not manufacture compiler identities.
2. **Focused reproductions first.** Reuse the original staged live fixture without Package.swift, including `store as? MemoryCatalogStore`, as an offline regression. Add routing tests for primary success, partial enrichment, recognized startup unavailability and unresolved/ambiguous repository matches. Include a shadowed binding, a name-only candidate that cannot prove association, a source-search metadata miss and changed/pending-source evidence within these boundary tests. Show failures before implementation; avoid an expanding edge-case catalog.
3. **Binding and repository enrichment.** Implement the small binding parser around existing tree/name/scope primitives, then the enrichment parser using existing bounded search, candidate analysis (which owns reading) and ownership services. Use the exact supplied buffer and context, preserve source identities and reuse batch-local work keyed by snapshot/query. Metadata search is not exhaustive declaration proof. Do not fabricate a prepared discovery target or compiler identity.
4. **Outer fallback decorator.** Wire it outside the initializing decorator through the current language-selected session factory. Normalize recognized provider unavailability; propagate programming/input errors. Retain resolved primary evidence and record failed startup once per batch.
5. **Typed evidence consumers.** Update only the approved resolution/provenance adapters, evidence rendering, replay and eligibility consumers required to use repository facts. SourceKit still supplies semantic proof where available; repository facts have their own origin and identity. Keep rule classification wording and severity policy stable.
6. **Offline verification.** Run the original source-only regression, focused routing/evidence checks, existing semantic/SDK/lifecycle tests, prospective-buffer safeguards and relevant broader offline checks. Verify that lookup misses do not imply external ownership.
7. **Measurement and explicit live gate.** Measure SourceKit-plus-repository cost on the original reproduction, including search/read counts and startup reuse. Seek explicit authorization before live model tests. If authorized, report metrics and failure causes without changing prompts or expectations to match model output.

Keep write review enabled. Present any requested unrelated refactor before expanding scope. Preserve unrelated staged/unstaged work and public workflow IDs and schemas.

## Evidence motivating reopening

The four Codex gate cases on 2026-10-30 reached their expected allow/deny decisions but all failed verification. Aggregate fixture-1 retained three unresolved symbol roles for `store`. An offline reproduction of the same source-only project returned `normal` settings containing only SDK and individual-file arguments, with empty value/contract/destination lookups. The current early return on `normal` does not establish cross-file context.

The live case also had four individual classification-step rejections across two submitted batches; those were retried. Legacy completion/transcript-reader failures and aggregate fixture-2's missing ISP coverage assertion are separate from repository fallback. They must not be hidden by fixture or provenance changes.

## Implemented baseline retained as historical evidence

- Existing initialization decorator, typed RPC payloads, bounded readiness synchronization and batch-owned cleanup are implemented.
- Supported SwiftPM/native-overlay recovery, shared native-worker use, typed symbol categories and metadata failure handling are implemented.
- The user approved the construction split and common testSupport/**/fixtures/** write-review exclusion.
- The cold-import cycle was corrected using canonical subprocess contracts and existing JsonLoading/JsonLoader; no new JSON parser types were introduced.
- The last full offline run before reopening passed **3353 tests, 4 skipped and 375 subtests**, in 175.56 seconds. It did not cover the original source-only fallback requirement.
- Earlier median semantic-session totals were 90 ms standalone, 595 ms cold package, 421 ms ready package, 890 ms unwritten SwiftPM source and 1119 ms composed Store parsing. Those timings exclude repository fallback, which was not implemented when those samples were taken.
- Raw historical timings remain in the ignored `.solid-coder/.artifacts/test/semantic-context-measurement/implemented.json`; the spec retains their scope and limitations.

## Current completion checklist

### Regression checkpoint — 2026-10-30, before production changes

Added offline behavioral regressions through the current SwiftInspectionSessionFactory boundary under `tests/mcp-server/source/analysis/provenance/session/`: `test_repository_provider_recovery.py`, `test_repository_primary_preservation.py` and `test_repository_binding_evidence.py`. Shared staging/provider support and neutral `fixture-3.swift` belong to `testSupport/mcp-server/source/analysis/provenance/`. The original catalog source/support assets are reused without Package.swift; prospective targets remain absent from disk. Independent pytest functions keep scenarios focused without protocol/facade scaffolding around test classes.

- New regressions: **9 failed, 4 passed**. Failures expose empty-primary recovery, unavailable startup recovery, partial evidence enrichment, repository identity/hash/location evidence, parameter shadowing, name-only binding limits, ambiguous repository candidates and the missing search route on metadata misses.
- The real SourceKit reproduction is the ninth failure, but currently stops earlier with `ConnectionError: Semantic service closed during workspace/synchronize.` It does not establish that this run reached the original empty-symbol condition. The deterministic empty-reply regression reproduces that condition separately.
- Passing controls: complete primary evidence bypasses repository search; semantic ambiguity is retained; programming errors propagate; missing declarations remain unknown rather than external.
- Existing initialization, inspection-operation and candidate-read suites: **15 passed**, including pending-sibling protection and changed-source hash rejection. These safeguards are reused rather than duplicated.
- Production code, workflows, prompts, scoring and review configuration were unchanged. No live test suite was run. Stop here and present failures before implementation. The provider exception allowlist and exact implementation/consumer changes still require their planned review.

### Implemented checkpoint — 2026-10-30

- Implemented the three parsers and repository declaration variant using the existing parser/operation/ownership contracts. Retained semantic/SDK evidence, conservative pending-sibling checks and unchanged classifier-facing renderer wording.
- Reused the existing absolute-path validator via AfterValidator, ContentHashing, ProjectDirectory, source search/read/analysis factories, reference matching and scope/name/annotation parsers. The binding locator takes a lookup callable; parameter internal-name selection belongs to the existing member-name parser. No extra validation, lookup or name-selection class was introduced.
- Audited recovery is limited to OSError subclasses. SourceKitInspectionSession remembers recognized startup failure once; unrelated errors propagate. Provider attempts are separate from remaining limitations.
- Added the authored TYPE_REFERENCE enum value rather than presenting cast/annotation references as inheritance. Repository annotation lookup rejects qualified names; a focused regression first reproduced a false developer classification for Foundation.URLResponse beside a repository URLResponse.
- Corrected the offline staging precondition with existing GitWorkingTreeFixture. The search API already requires Git; no production boundary was relaxed. Neither Package.swift nor a target disk write was added.
- Final result: **85 passed in 4.91 seconds**, comprising 14 new fallback tests and 71 existing checks. Existing semantic tests ran outside the sandbox, where SourceKit works; its restricted-process error was `SOURCEKITD FATAL ERROR: Service is invalid`. No semantic assertions were weakened.
- No workflow, prompt, scoring or review-configuration changes and no live model runs. Preserve SPEC-076 as separate work. Suite elapsed time does not establish fallback latency; the dedicated measurement below supplies that separate evidence.

### Offline overhead measurement — 2026-10-30

Original fixture-1: the exact primary source and six supporting Swift files staged by RepositoryFallbackProject, with Git initialized, no Package.swift and no target disk write. Seven pairs alternate semantic-first/fallback-first, after one excluded warmup per mode. Every measured sample uses a fresh temporary project and SourceKit session; OS caches are warm. Timing includes parser construction, one inspection/startup and batch cleanup, excluding imports, fixture staging and instrumentation setup. SourceKit runs outside the sandbox; no LLM/live calls.

The semantic-only control uses the same current factory but returns its injected primary parser instead of the outer fallback decorator. Both modes therefore share construction of repository collaborators: this isolates fallback execution overhead, not historical pre-feature factory construction cost. Instrumentation delegates to the real operations and counts Python Swift-file reads in repository search/read stages; SourceKit-internal I/O is outside these counts.

| Measurement | Semantic-only control | Semantic + fallback |
|---|---:|---:|
| Median total | 203.67 ms | 224.52 ms |
| Observed total range | 200.45–225.80 ms | 221.07–264.39 ms |
| Median parser construction | 1.25 ms | 1.39 ms |
| Median repository enrichment stage | 0 ms | 20.92 ms |
| Search calls per inspection | 0 | 2 |
| Candidate-read calls per inspection | 0 | 2 |
| Source file reads during searches | 0 | 12 |
| Candidate file reads | 0 | 3 |
| Source analysis calls | 0 | 4 |
| SourceKit startups / semantic lookups | 1 / 2 | 1 / 2 |
| Verified inspections | 0/7 | 7/7 |

Median paired total overhead: **20.61 ms**, observed paired range **19.67–46.61 ms**. All three semantic-only roles remain unresolved; fallback establishes repository/developer evidence for value, contract and destination in every sample. No startup failure was normalized in these measured comparisons.

The two searches are CatalogStoring and MemoryCatalogStore. Each scans six physical support files plus the authoritative in-memory primary (14 source entries considered, 12 disk reads total). Candidate reading loads MemoryCatalogStore.swift once for the first query and twice for the second, whose results contain two units from that file. Candidate analysis deduplicates after reading; it analyzes the primary and support file once per query (four analysis calls). Thus there are 15 repository file reads across six unique physical files, not 15 distinct files. No optimization was applied during measurement.

An additional same-batch repeat probe took 3.85 ms semantic-only and 4.50 ms with fallback; the fallback stage itself took 0.29 ms. Both repeats made zero additional searches/candidate reads/analyses/startups and two semantic lookups. This is one cache probe per mode, not a repeat-latency median.

Raw samples, methodology, source/runtime hashes, count variants and a per-query read trace are saved in the ignored `.solid-coder/.artifacts/test/semantic-context-measurement/repository-fallback.json`. These results describe this small isolated fixture and warm filesystem caches, not large-repository scan costs or full health-check/model latency. Production code, prompts, workflows, scoring and fixtures were unchanged by this measurement.

- [x] Concrete typed evidence/failure/consumer design reviewed.
- [x] Three new parser interfaces, their existing dependencies and the repository-evidence variant reviewed; action-synonym reuse audit retained in the spec.
- [x] Original source-only and focused routing regressions reproduced.
- [x] Repository enrichment and outer fallback implemented and wired.
- [x] Evidence origin, identity, eligibility, replay and pending-buffer safety verified.
- [x] Relevant offline tests and original reproduction pass.
- [x] Actual fallback cost recorded; the later authorized live run is reported separately below.

### Live consumer follow-up and saved-run verification — 2026-10-30

The authorized four default Codex cases returned the expected deny/allow decisions, but all four tests failed verification. Aggregate fixture-1 now classifies the original cast as ABSTRACTION_BYPASS and scores LSP-1 severe. Its live verifier still assumed every verified role exposed a compiler symbol_id; that test-support consumer was missed in the earlier audit.

LiveGateResultVerification now uses the existing typed resolution serializer to project only kind plus symbol_id or repository identity for binding uniqueness. It preserves the existing uniqueness expectation, supports mixed evidence and excludes hash/evidence differences from identity. No production code, scoring, expectations or prompts changed. Three focused regressions reproduced the AttributeError before the fix. All 18 gate/assertion checks pass afterward, and result verification of the saved aggregate fixture-1 run passes unchanged expectations with its original denial text. No new model call was made for this replay.

Remaining live failures are separate: legacy fixture-1 made a post-completion exec call; legacy fixture-2 hit the transcript JavaScript reader error; aggregate fixture-2 lacked expected ISP coverage. The live fixture parity/complete-review gap remains SPEC-076 work. The captured failed-run status is retained; saved result replay does not relabel the full suite green.

The deny token analysis used existing CodexProtocolReader, typed token events and EventParser. Aggregate deny reviewed 100 lines/three declarations, with 97 unique model assignments and three rejected classifications; allow reviewed 21 lines/one declaration with 18 assignments and no rejections. Deny used 425,301 cumulative tokens (357,376 cached input, 55,577 uncached input, 12,348 output), versus allow's 187,328. Against legacy deny's 251,631, 157,440 of the 173,670 extra tokens are cached input. Deny's largest single input was 62,055 tokens, rather than a 425k single prompt. The harness crash happened after model execution and did not cause this usage. Raw comparison/replay summary is in the ignored `.solid-coder/.artifacts/test/semantic-context-measurement/deny-token-breakdown.json`; original live artifacts remain unchanged.

### Output-budget parity follow-up — 2026-10-30

The captured second rejection reply was reported as 15,936 tokens and truncated by the client. The shared CodexLiveSessionRunner generated a 262144 tool_output_token_limit, but the real gate's CodexCommandBuilder used --ignore-user-config without passing that setting. The user requested equivalent arguments/settings.

The minimal production fix now passes `-c tool_output_token_limit=262144` in CodexCommandBuilder, preserving its existing inline MCP registration and isolation. New offline regressions capture actual shared-runner arguments/generated config and actual gate arguments, checking effective budget parity and the gate's explicit override despite conflicting persistent configuration. Before the fix the gate had no effective budget; after it, the selected checks pass: **36 tests and four subtests** across command parity, existing live-session runner, health command/execution and factory coverage. No model ran.

A prepared full consolidation would have made CodexLiveSessionRunner delegate to the production command builder. Write review rejected touching that existing class and required extracting setup/auth, installation/trust, execution and artifact/evidence collaborators plus other existing-class fixes. That broad refactor was not applied. The user allowed the smaller equivalent-settings solution; the existing runner is unchanged and the cross-path regression prevents silent default-budget drift. The new regression's policy is default parity, not overriding the shared runner's intentional isolated configuration.

This fixes the observed gate configuration omission. It does not yet prove that code-mode exec's separate per-call output budget is raised: the captured exec calls had no explicit max_output_tokens override. The global Codex setting is documented as an output-history budget. Preserve this distinction and validate end-to-end output delivery before declaring truncation resolved or drawing new live performance conclusions. No prompts, workflow scoring, test expectations, user-level Codex settings or live runs changed.

