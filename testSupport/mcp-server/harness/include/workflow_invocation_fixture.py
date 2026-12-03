"""Stages discovered workflows and plans invocations through the normal loader."""

from pathlib import Path

import yaml
from harness.flow_engine_assembly_factory import FlowEngineAssemblyFactory
from harness.models import RunState
from harness.run.run_context_builder import RunContextBuilder
from harness.step.step_outputs import StepOutputs
from harness.workflow.workflow_context_values_mapper import WorkflowContextValuesMapper
from harness.workflow.workflow_persister_factory import WorkflowPersisterFactory
from health.config.flow_engine_config import FlowEngineConfig

"""
solid-name: WorkflowInvocationFixture
solid-category: test-support
solid-spec: [SPEC-080]
solid-description: Stages discoverable child workflows, binds prepared values, and resolves the runtime include plan.
"""


class WorkflowInvocationFixture:
    def __init__(self, project: Path) -> None:
        self._project = project
        self.items = [
            {"symbol": "same", "enabled": True, "identity": "a"},
            {"symbol": "same", "enabled": False, "identity": "b"},
            {"symbol": "same", "enabled": True, "identity": "c"},
        ]
        self.params = {"source": "struct ExistsOnlyInParent {}"}
        self.prepared = ["declaration", "reference"]
        self._write("first-worker", [{"id": "inspect", "prompt": "Inspect."}])
        self._write("second-worker", [{"id": "verify", "prompt": "Verify."}])

    def include(
        self, workflow="first-worker", *, items=True, mode=None, batch=False
    ) -> dict:
        include = {
            "include": {"workflow": workflow},
            "as": workflow,
            "depends_on": ["prepare"],
        }
        if items:
            source = "{{steps.prepare.outputs.items}}"
            include["for_each"] = (
                {"source": source, "mode": "batch", "label": "{{item.symbol}}"}
                if batch
                else source
            )
        if mode is not None:
            include["delegate"] = mode
        return include

    def resolve(
        self, includes, *, parallel=True, setting=None, items=None, consumer=None
    ):
        configured = {} if setting is None else {"parallel_delegate": setting}
        config = FlowEngineConfig.model_validate(configured)
        assembly = FlowEngineAssemblyFactory().build(
            parallel_delegate=lambda: config.parallel_delegate
        )
        steps = [
            {
                "id": "prepare",
                "prompt": "Prepare.",
                "outputs": [
                    {"name": "items", "type": "data", "schema": {"type": "array"}},
                    {"name": "data", "type": "data", "schema": {"type": "array"}},
                ],
            }
        ]
        if parallel:
            steps.append(
                {
                    "group": "workers",
                    "execution": {"mode": "parallel"},
                    "steps": includes,
                }
            )
        else:
            steps.extend(includes)
        if consumer:
            steps.append({"id": "join", "prompt": "Join.", "depends_on": [consumer]})
        flow_path = self._write("parent", steps)
        workflow_paths = [str(self._project / "workflows")]
        flow = assembly.flow_loader.load(str(flow_path), workflow_paths)
        snapshot = self._project / "snapshot"
        snapshot.mkdir(exist_ok=True)
        WorkflowPersisterFactory().make().persist(snapshot, flow)
        restored = assembly.flow_loader.load(str(snapshot / "workflow.yaml"), [])
        state = RunState(
            completed={
                "prepare": StepOutputs(
                    {
                        "items": self.items[:2] if items is None else items,
                        "data": self.prepared,
                    }
                )
            },
            running=[],
            turn_count=1,
            status="running",
        )
        context = RunContextBuilder(WorkflowContextValuesMapper()).build(
            self.params, state
        )
        return assembly.dynamic_step_resolver.resolve(restored, state, context)

    def _write(self, flow: str, steps: list[dict]) -> Path:
        package = self._project / "workflows" / flow
        package.mkdir(parents=True, exist_ok=True)
        path = package / "workflow.yaml"
        path.write_text(
            yaml.safe_dump({"id": flow, "name": flow, "max_turns": 5, "steps": steps})
        )
        return path
