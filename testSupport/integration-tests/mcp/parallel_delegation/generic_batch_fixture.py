"""Stages and drives workflow packages with unrelated domains and output schemas."""

import json
import shutil
from pathlib import Path

import yaml
from hooks.support.hook_utils import solid_coder_project_dir
from parallel_delegation.child_workflow import DelegationChildWorkflow

_FIXTURE = Path(__file__).parent / "fixtures" / "fixture-2"


class GenericDelegationBatchFixture:
    def __init__(self, project: Path, *, mode: str) -> None:
        self.project = project
        self.runs = solid_coder_project_dir(project) / "runs" / "subagents"
        self.outputs = json.loads((_FIXTURE / "submissions.json").read_text())
        workflows = project / "workflows"
        for name in ("parent", "invoice-total", "delivery-plan"):
            shutil.copytree(_FIXTURE / name, workflows / name)
        if mode != "session":
            parent = workflows / "parent" / "workflow.yaml"
            document = yaml.safe_load(parent.read_text())
            group = document["steps"][1]
            if mode == "inline":
                del group["execution"]
            else:
                for include in group["steps"]:
                    include["delegate"] = "subagent"
            parent.write_text(yaml.safe_dump(document, sort_keys=False))

    def submissions(self, ready: dict) -> dict:
        return {
            step["instance_id"]: self.outputs[step["step_id"].rsplit(".", 1)[-1]]
            for step in ready["steps"]
        }

    def finish_child(self, child: DelegationChildWorkflow) -> None:
        workflow_id = child.call["arguments"]["flow"]
        expected_steps = {
            "invoice-total": ["calculate_amount"],
            "delivery-plan": ["assign_carrier", "build_routes"],
        }
        result = child.started
        for name in expected_steps[workflow_id]:
            assert [step["step_id"] for step in result["steps"]] == [name], result
            result = child.endpoint.next(child.run_id, self.submissions(result))
            assert result.get("error") is None, result
        assert result["status"] == "done", result
