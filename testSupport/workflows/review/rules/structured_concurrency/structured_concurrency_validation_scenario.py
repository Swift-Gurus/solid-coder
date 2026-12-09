"""Defines the canonical Structured Concurrency rule validation scenario."""

from pathlib import Path

from testSupport.workflows.review.expectations.rule_analysis_expectation import (
    RuleAnalysisExpectation,
)
from testSupport.workflows.review.expectations.rule_metric_expectation import (
    RuleMetricExpectation,
)
from testSupport.workflows.review.validation.rule_validation_scenario import (
    RuleValidationScenario,
)

PROJECT_ROOT = Path(__file__).resolve().parents[5]

_VERIFIED = {
    "status": "VERIFIED",
    "reasoning": "The complete fixture provides the relevant source.",
    "evidence": "ProfileSynchronizer in fixture-1.swift.",
}


def _sequential_await(
    location: str,
    evidence: str,
    reasoning: str = "The calls have no result dependencies or state effects.",
    has_sequential_peer: bool = True,
    requires_ordering: bool = False,
) -> dict:
    return {
        "has_sequential_peer": has_sequential_peer,
        "has_data_dependency": False,
        "requires_ordering": requires_ordering,
        "has_conflicting_effects": False,
        "location": location,
        "reasoning": reasoning,
        "evidence": evidence,
    }


STRUCTURED_CONCURRENCY_VALIDATION_SCENARIO = RuleValidationScenario(
    workflow_id="structured-concurrency",
    rule_path=PROJECT_ROOT / "references/coding/apple/StructuredConcurrency/rule.md",
    fixture_path=PROJECT_ROOT
    / "testSupport/flow-engine/rules/structured-concurrency/fixtures/fixture-1.swift",
    analysis=[
        RuleAnalysisExpectation(
            step_id="classify_concurrency_models",
            output={
                "verification": dict(_VERIFIED),
                "models": [
                    {
                        "has_async": True,
                        "has_gcd": True,
                        "has_async_callbacks": False,
                        "legacy_bridge_only": False,
                        "location": "ProfileSynchronizer",
                        "reasoning": "The async type dispatches unrelated GCD work.",
                        "evidence": "async synchronize(); DispatchQueue.main.async",
                    }
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_task_lifecycle",
            output={
                "verification": dict(_VERIFIED),
                "tasks": [
                    {
                        "kind": "TASK",
                        "has_stored_handle": False,
                        "has_cancellation_path": False,
                        "is_test_code": False,
                        "location": "synchronize Task",
                        "reasoning": "The created task is neither retained nor cancelled.",
                        "evidence": "Task { await refreshCache() }",
                    }
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_safety_bypasses",
            output={
                "verification": dict(_VERIFIED),
                "bypasses": [
                    {
                        "kind": "UNCHECKED_SENDABLE",
                        "is_synchronization_primitive": False,
                        "location": "ProfileSynchronizer annotation",
                        "reasoning": "The type synchronizes profiles, not OS locking.",
                        "evidence": "ProfileSynchronizer: @unchecked Sendable",
                    }
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_sequential_awaits",
            output={
                "verification": dict(_VERIFIED),
                "awaits": [
                    _sequential_await(
                        "synchronize fetchProfile",
                        "await fetchProfile(); private func fetchProfile() async {}",
                    ),
                    _sequential_await(
                        "synchronize fetchPermissions",
                        "await fetchPermissions(); private func fetchPermissions() async {}",
                    ),
                    _sequential_await(
                        "synchronize fetchPreferences",
                        "await fetchPreferences(); private func fetchPreferences() async {}",
                    ),
                    _sequential_await(
                        "Task refreshCache",
                        "Task { await refreshCache() }",
                        reasoning="This await is alone in its own Task closure.",
                        has_sequential_peer=False,
                    ),
                    _sequential_await(
                        "synchronize Task.sleep",
                        "semaphore.wait(); try? await Task.sleep(nanoseconds: 1_000_000_000)",
                        reasoning="The synchronization wait separates this delay from the fetch sequence.",
                        has_sequential_peer=False,
                        requires_ordering=True,
                    ),
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_bridges",
            output={
                "verification": dict(_VERIFIED),
                "bridges": [
                    {
                        "kind": "BLOCKING_WAIT",
                        "blocks_async_execution": True,
                        "location": "synchronize semaphore.wait",
                        "reasoning": "The synchronous wait blocks the async function.",
                        "evidence": "let semaphore = DispatchSemaphore(value: 0); semaphore.wait()",
                    }
                ],
            },
        ),
        RuleAnalysisExpectation(
            step_id="classify_durations",
            output={
                "verification": dict(_VERIFIED),
                "durations": [
                    {
                        "uses_nanosecond_sleep": True,
                        "is_raw_integer_duration": True,
                        "location": "synchronize Task.sleep",
                        "reasoning": "A raw nanosecond sleep is used.",
                        "evidence": "Task.sleep(nanoseconds: 1_000_000_000)",
                    }
                ],
            },
        ),
    ],
    metrics=[
        RuleMetricExpectation(
            step_id="model_mixing",
            metric_id="SC-1",
            detection_id="SC-1",
            detection_name="Concurrency Model Mixing",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="orphaned_tasks",
            metric_id="SC-2",
            detection_id="SC-2",
            detection_name="Unstructured Task Lifecycle",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="safety_bypasses",
            metric_id="SC-3",
            detection_id="SC-3",
            detection_name="Concurrency Safety Bypasses",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="independent_sequential_awaits",
            metric_id="SC-4",
            detection_id="SC-4",
            detection_name="Sequential vs Concurrent Await",
            value=3,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="blocking_bridges",
            metric_id="SC-5",
            detection_id="SC-5",
            detection_name="Sync-to-Async Bridging",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
        RuleMetricExpectation(
            step_id="raw_duration_count",
            metric_id="SC-6",
            detection_id="SC-6",
            detection_name="Duration API",
            value=1,
            severity="SEVERE",
            mcp_owned=True,
        ),
    ],
    final_severity="SEVERE",
    included_file_extensions=[".swift"],
    included_tags=["structured-concurrency"],
    has_authored_exceptions=False,
    has_exception_step=False,
)
