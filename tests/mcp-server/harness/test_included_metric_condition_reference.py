"""Reproduces sibling-output condition lookup across include execution modes."""

import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "mcp-server"))

from harness.flow_engine_assembly_factory import FlowEngineAssemblyFactory
from harness.review.review_result import ReviewResult
from harness.support.operation_workflow_integration_driver import (
    OperationWorkflowIntegrationDriver,
)


@pytest.mark.parametrize(
    "mode,presentation", [("granular", "individual"), ("aggregate", "combined")]
)
@pytest.mark.parametrize(
    "reference_step", ["classify", "child.classify"], ids=["local", "qualified"]
)
@pytest.mark.parametrize("expected_status", ["VERIFIED", "UNVERIFIED"])
def test_verified_sibling_output_allows_metric_in_each_mode(
    tmp_path, mode, presentation, reference_step, expected_status
):
    child = (
        ROOT / "testSupport/flow-engine/include/fixtures/fixture-1/workflow.yaml"
    ).read_text()
    reference = "{{steps." + reference_step + ".outputs.verification.status}}"
    child = child.replace("{{steps.classify.outputs.verification.status}}", reference)
    child = child.replace("equals: VERIFIED", f"equals: {expected_status}")
    (tmp_path / "child.yaml").write_text(child)
    driver = OperationWorkflowIntegrationDriver(tmp_path, [])
    driver.write_workflow(
        yaml.safe_dump(
            {
                "id": "reference-parent",
                "name": "Reference Parent",
                "max_turns": 8,
                "execution": {"mode": mode},
                "presentation": {"mode": presentation},
                "rule": {
                    "exception": {
                        "is_exception": False,
                        "additional_info": {
                            "reasoning": "No exception.",
                            "evidence": "Reference contract.",
                        },
                    }
                },
                "steps": [{"include": "./child.yaml", "as": "child"}],
            },
            sort_keys=False,
        )
    )

    started = driver.start()
    assert started.error is None, started.error
    assert len(started.steps) == 1
    classification = {
        "verification": {"status": "VERIFIED"},
        "findings": ["one finding"],
        "additional_info": {
            "reasoning": "The source was verified and contains one finding.",
            "evidence": "One supplied finding.",
        },
    }
    step = started.steps[0]
    submission = (
        {"child-1": {"child": {"classify": classification}}}
        if mode == "aggregate"
        else {step.instance_id: classification}
    )
    finished = driver.advance(submission)
    assert finished.error is None, finished.error
    assert finished.status == "done"
    run_directory = tmp_path / "runs" / started.run_id
    state = (
        FlowEngineAssemblyFactory()
        .build()
        .event_replayer.replay(str(run_directory / "events.jsonl"))
    )
    result = ReviewResult.model_validate_json(
        (run_directory / "results/review/result.json").read_text()
    )
    metrics = {
        metric.observation_id: metric
        for rule in result.rule_results
        for metric in rule.metrics
    }
    assert metrics["unconditional"].value == 1
    if expected_status == "UNVERIFIED":
        assert "conditional" not in metrics
        assert len(state.skipped) == 1
        return
    assert "conditional" in metrics, (
        mode,
        presentation,
        reference,
        list(state.skipped.values()),
    )
    assert metrics["conditional"].value == 1
    assert not state.skipped
    assert (
        metrics["conditional"].additional_info
        == metrics["unconditional"].additional_info
    )
