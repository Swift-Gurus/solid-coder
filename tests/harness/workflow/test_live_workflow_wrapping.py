"""Checks generic scenario wrapping without starting a model session."""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "mcp-server"))

import pytest
from harness.flow_engine_assembly_factory import FlowEngineAssemblyFactory
from pydantic import create_model

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)
from testSupport.harness.workflow.live_workflow_e2e_live_base import (
    LiveWorkflowE2ELiveBase,
)
from testSupport.harness.workflow.live_workflow_scenario import LiveWorkflowScenario


@pytest.mark.parametrize("workflow_id", ["first-workflow", "second-workflow"])
@pytest.mark.parametrize(
    "mode,presentation", [("granular", "individual"), ("aggregate", "combined")]
)
def test_supplied_workflow_inherits_requested_modes(
    tmp_path, workflow_id, mode, presentation
):
    directory = tmp_path / ".solid-coder/workflows" / workflow_id
    directory.mkdir(parents=True)
    (directory / "workflow.yaml").write_text(
        f"id: {workflow_id}\nname: Test workflow\nmax_turns: 4\nsteps:\n  - id: inspect\n    prompt: Inspect source.\n"
    )
    scenario = LiveWorkflowScenario(
        workflow_id=workflow_id,
        parameters=create_model("EmptyParameters")(),
        artifact_scope=LiveSessionArtifactScope(domain="review", scenario="wrapping"),
        execution_mode=mode,
        presentation_mode=presentation,
        workflow_alias="candidate",
    )
    wrapped = LiveWorkflowE2ELiveBase._wrap_scenario(
        SimpleNamespace(execution_project_root=tmp_path), scenario
    )
    entry = directory.parent / wrapped.workflow_id / "workflow.yaml"
    loaded = (
        FlowEngineAssemblyFactory()
        .build()
        .flow_loader.load(str(entry), [str(directory.parent)])
    )
    child = next(
        (group for group in loaded.alias_groups if group.alias == "candidate"), loaded
    )
    assert child.execution.value == mode
    assert child.presentation.value == presentation
    assert [step.id for step in loaded.steps] == ["candidate.inspect"]
    assert wrapped.parameters is scenario.parameters
    assert wrapped.artifact_scope is scenario.artifact_scope


def test_unwrapped_scenario_is_unchanged(tmp_path):
    scenario = LiveWorkflowScenario(
        workflow_id="existing",
        parameters=create_model("EmptyParameters")(),
        artifact_scope=LiveSessionArtifactScope(domain="review", scenario="wrapping"),
    )
    assert (
        LiveWorkflowE2ELiveBase._wrap_scenario(
            SimpleNamespace(execution_project_root=tmp_path), scenario
        )
        is scenario
    )
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(
    "mode,presentation", [("granular", "individual"), ("aggregate", "combined")]
)
def test_multiple_workflows_share_the_existing_wrapper(tmp_path, mode, presentation):
    for name in ("first", "second"):
        directory = tmp_path / ".solid-coder/workflows" / name
        directory.mkdir(parents=True)
        (directory / "workflow.yaml").write_text(
            f"id: {name}\nname: Example\nmax_turns: 4\nsteps:\n  - id: inspect\n    prompt: Inspect source.\n"
        )
    scenario = LiveWorkflowScenario(
        workflow_id="first",
        included_workflows=("first", "second"),
        parameters=create_model("EmptyParameters")(),
        artifact_scope=LiveSessionArtifactScope(domain="review", scenario="wrapping"),
        execution_mode=mode,
        presentation_mode=presentation,
    )
    wrapped = LiveWorkflowE2ELiveBase._wrap_scenario(
        SimpleNamespace(execution_project_root=tmp_path), scenario
    )
    directory = tmp_path / ".solid-coder/workflows"
    loaded = (
        FlowEngineAssemblyFactory()
        .build()
        .flow_loader.load(
            str(directory / wrapped.workflow_id / "workflow.yaml"),
            [str(directory)],
        )
    )
    assert [step.id for step in loaded.steps] == [
        "subject_0.inspect",
        "subject_1.inspect",
    ]
    assert all(
        group.execution.value == mode and group.presentation.value == presentation
        for group in loaded.alias_groups
    )
