from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "mcp-server"))

from testSupport.workflows.review.rules.structured_concurrency.structured_concurrency_flow_case import (
    StructuredConcurrencyFlowCase,
)

"""
solid-name: TestStructuredConcurrencyBypassFlow
solid-category: integration-test
solid-spec: [SPEC-039, SPEC-055, SPEC-083]
solid-description: Verifies structured concurrency safety bypass and bridge scoring including synchronization primitive and continuation allowances.
"""


class TestStructuredConcurrencyBypassFlow(StructuredConcurrencyFlowCase):
    __test__ = True

    def test_synchronization_primitive_exempts_only_unchecked_sendable(self) -> None:
        bypasses = self.SCENARIO.analysis[2].output["bypasses"]
        bypasses[0]["is_synchronization_primitive"] = True
        bypasses.append(
            {
                **bypasses[0],
                "kind": "NONISOLATED_UNSAFE",
                "location": "Lock unsafe member",
                "evidence": "nonisolated(unsafe) var state",
            }
        )

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[2].value, 1
        )

    def test_lock_owned_state_without_a_bypass_scores_zero_safety_bypasses(
        self,
    ) -> None:
        self.SCENARIO.analysis[2].output["bypasses"] = []

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[2].value, 0
        )

    def test_necessary_continuation_does_not_exempt_invalid_resumption(self) -> None:
        self.SCENARIO.analysis[4].output["bridges"] = [
            {
                "kind": "CONTINUATION",
                "native_async_available": False,
                "resumes_exactly_once": True,
                "location": "validBridge",
                "reasoning": "A necessary callback bridge resumes once.",
                "evidence": "legacyCallback { continuation.resume(returning: $0) }",
            },
            {
                "kind": "CONTINUATION",
                "native_async_available": False,
                "resumes_exactly_once": False,
                "location": "invalidBridge",
                "reasoning": "One branch never resumes.",
                "evidence": "if failed { return }",
            },
            {
                "kind": "CONTINUATION",
                "native_async_available": True,
                "resumes_exactly_once": True,
                "location": "unnecessaryBridge",
                "reasoning": "A native async alternative is available.",
                "evidence": "API exposes async fetch()",
            },
        ]

        completed = self.harness.runner.complete()

        self.assertEqual(
            self.harness.results.rule_result(completed.run_id).metrics[4].value, 2
        )
