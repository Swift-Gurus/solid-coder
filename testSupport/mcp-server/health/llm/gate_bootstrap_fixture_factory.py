"""Constructs the production gate bootstrap without launching a client."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import workflow_health_checker_factory as factory_module
from code_health_check_request import CodeHealthCheckRequest
from gate_flow_prompt_builder import GateFlowPromptBuilder
from llm_config import LlmConfig
from solid_coder_config import SolidCoderConfig

"""
solid-name: GateBootstrapFixtureFactory
solid-category: factory
solid-description: Creates source-review bootstrap fixtures through production composition.
"""


class GateBootstrapFixtureFactory:
    def make(self, root: Path, backend: str) -> GateFlowPromptBuilder:
        with (
            patch.object(factory_module, "FlowRunOrchestratorFactory"),
            patch.object(factory_module, "SourceOperationRegistrationsFactory"),
            patch.object(factory_module, "ReviewOperationRegistrationsFactory"),
            patch.object(factory_module, "WorkflowHealthChecker") as checker,
        ):
            factory_module.WorkflowHealthCheckerFactory(
                plugin_root=root,
                project_root=root,
                config=SolidCoderConfig(llm=LlmConfig(backend=backend)),
                strategy=MagicMock(),
                mcp_config="{}",
            ).make(
                CodeHealthCheckRequest(
                    content="struct Example {}",
                    path=str(root / "Example.swift"),
                    language="Swift",
                    parent_session_id="parent",
                    cwd=str(root),
                )
            )
        return checker.call_args.kwargs["prompt_builder"]
