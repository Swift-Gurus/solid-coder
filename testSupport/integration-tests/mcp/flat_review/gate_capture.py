from pathlib import Path
from unittest import TestCase
from unittest.mock import MagicMock, patch

from write_gate_coordinator_factory import WriteGateCoordinatorFactory

from testSupport.harness.live_review.assertions.expectation_loader import (
    LiveReviewExpectationLoader,
)
from testSupport.harness.live_review.gate.gate_fixture_context_factory import (
    GateFixtureContextFactory,
)
from testSupport.harness.live_review.gate.live_gate_project_preparation import (
    LiveGateProjectPreparation,
)
from testSupport.harness.review_comparison.review_comparison_source_project import (
    ReviewComparisonSourceProject,
)

"""
solid-name: WorkflowGateCapture
solid-category: unit-test
solid-spec: [SPEC-079]
solid-description: Captures the initial workflow-gate prompt for a prospective fixture write.
"""


class WorkflowGateCapture:
    def capture(self, assertions: TestCase) -> str:
        repository = Path(__file__).resolve().parents[4]
        case = GateFixtureContextFactory(repository).make(assertions, "workflow", 1)
        LiveGateProjectPreparation(
            case, ReviewComparisonSourceProject, LiveReviewExpectationLoader()
        ).prepare()
        (case.project.root / ".solid-coder/config.toml").write_text(
            "code_review_on_write_enabled = true\n"
            '[feature_flags]\nhealth_check_mode = "workflow"\n'
            '[llm]\nbackend = "codex"\nmodel = "gpt-5.6-terra"\n',
            encoding="utf-8",
        )
        strategy = MagicMock()
        runner = strategy.make_workflow_runner.return_value
        runner.run.return_value = "Captured initial prompt."
        gate = MagicMock()
        with patch(
            "configured_health_checker_factory.select_strategy", return_value=strategy
        ):
            WriteGateCoordinatorFactory().make_coordinator(gate).run(
                tool_name="Write",
                tool_input={
                    "file_path": str(case.project.review_target),
                    "content": case.content,
                },
                file_path=str(case.project.review_target),
                language="Swift",
                session_id="offline-workflow-gate",
                cwd=str(case.project.root),
            )
        runner.run.assert_called_once()
        strategy.make_runner.assert_not_called()
        assertions.assertFalse(case.project.review_target.exists())
        return runner.run.call_args.args[0]
