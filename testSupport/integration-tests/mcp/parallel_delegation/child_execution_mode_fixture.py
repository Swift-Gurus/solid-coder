"""Stages an aggregate-compatible review and its expected results."""

import json
from pathlib import Path

import pytest
import yaml
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)

_OUTPUTS = Path(__file__).parent / "fixtures/fixture-1/review-outputs.json"


@pytest.fixture
def child_execution_mode_case(tmp_path, mode, include_mode, selector, nested_mode):
    project = tmp_path / "project"
    case = LinkedDelegationCaseFactory().make(
        project,
        isolated=True,
        selector=selector,
        parallel_group=True,
        worker_setting="subagent",
    )
    case.project.prepared["units"] = case.project.units[:1]
    workflow = project / ".solid-coder/workflows/rule/workflow.yaml"
    document = yaml.safe_load(workflow.read_text())
    document["execution"] = {"mode": mode}
    document["steps"][1]["prompt"] = "Validate the finding from your inspection."
    if nested_mode is not None:
        group = {
            "group": "review",
            "with": {
                key: f"{{{{params.{key}}}}}"
                for key in ("review_unit", "review_file", "source_context")
            },
            "steps": document["steps"],
        }
        if nested_mode != "inherited":
            group["execution"] = {"mode": nested_mode}
        document["steps"] = [group]
        document.pop("outputs")
    workflow.write_text(yaml.safe_dump(document, sort_keys=False))
    if include_mode is not None:
        parent = project / ".solid-coder/workflows/parent/workflow.yaml"
        document = yaml.safe_load(parent.read_text())
        include = document["steps"][1]["steps"][0]
        include["execution"] = {"mode": include_mode}
        parent.write_text(yaml.safe_dump(document, sort_keys=False))
    expected = json.loads(_OUTPUTS.read_text())
    expected_join = (
        {} if nested_mode is not None else expected["inspect"] | expected["publish"]
    )
    return case, expected, expected_join
