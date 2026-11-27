"""Assembles the shared lifecycle around production workflow execution."""

from collections.abc import Callable
from pathlib import Path

from production_child.execution import ProductionWorkflowExecution
from production_child.runner_factory import ProductionWorkflowRunnerFactory

from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.live_session_request import LiveSessionRequest
from testSupport.harness.session.live_session_running import LiveSessionRunning

"""
solid-name: ProductionStopSessionFactory
solid-category: unit-test
solid-description: Constructs captured production-child Stop sessions.
"""


class ProductionStopSessionFactory:
    def make(
        self,
        run_id: str,
        arguments: tuple[str, ...] = (),
        prepare: Callable[[Path, LiveSessionRequest], dict[str, str]] | None = None,
    ) -> LiveSessionRunning:
        return (
            CodexLiveSessionRunnerFactory()
            .make_components(
                execution=ProductionWorkflowExecution(
                    run_id, ProductionWorkflowRunnerFactory(arguments)
                ),
                prepare=prepare,
                provision=lambda request, environment, artifacts: None,
            )
            .runner
        )
