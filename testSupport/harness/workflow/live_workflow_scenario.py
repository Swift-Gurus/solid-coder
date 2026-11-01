"""Defines one workflow invocation used by the shared live E2E contract."""

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

from testSupport.harness.session.live_session_artifact_scope import (
    LiveSessionArtifactScope,
)

"""
solid-name: LiveWorkflowScenario
solid-category: value
solid-description: Carries a workflow identity, typed parameters, and artifact ownership for one live E2E scenario.
"""


@dataclass(frozen=True)
class LiveWorkflowScenario:
    workflow_id: str
    parameters: BaseModel
    artifact_scope: LiveSessionArtifactScope
    model_context: str = ""
    execution_mode: Literal["granular", "aggregate"] | None = None
    presentation_mode: Literal["individual", "combined"] = "individual"
    workflow_alias: str = "subject"
    rule: dict | None = None
    included_workflows: tuple[str, ...] = ()
