"""Wraps selected workflows with the existing execution and presentation modes."""

from dataclasses import replace
from pathlib import Path

import yaml

from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario

"""
solid-name: LiveWorkflowScenarioWrapper
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Wraps selected workflows with the requested execution and presentation modes.
"""


class LiveWorkflowScenarioWrapper:
    def wrap(
        self, scenario: LiveWorkflowScenario, project_root: Path
    ) -> LiveWorkflowScenario:
        if scenario.execution_mode is None:
            return scenario
        wrapper_id = "live-workflow-wrapper"
        entry = project_root / ".solid-coder/workflows" / wrapper_id / "workflow.yaml"
        entry.parent.mkdir(parents=True, exist_ok=True)
        wrapper = {
            "id": wrapper_id,
            "name": "Live workflow execution contract",
            "max_turns": 64,
            "execution": {"mode": scenario.execution_mode},
            "presentation": {"mode": scenario.presentation_mode},
            "steps": [
                {
                    "include": {"workflow": workflow_id},
                    "as": scenario.workflow_alias
                    if not scenario.included_workflows
                    else f"{scenario.workflow_alias}_{index}",
                }
                for index, workflow_id in enumerate(
                    scenario.included_workflows or (scenario.workflow_id,)
                )
            ],
        }
        if scenario.rule is not None:
            wrapper["rule"] = scenario.rule
        entry.write_text(yaml.safe_dump(wrapper, sort_keys=False), encoding="utf-8")
        return replace(scenario, workflow_id=wrapper_id, execution_mode=None)
