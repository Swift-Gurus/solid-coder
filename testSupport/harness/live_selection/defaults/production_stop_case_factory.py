"""Constructs the default Codex Stop protocol invocation."""

from testSupport.harness.live_selection.case_definition import LiveCaseDefinition
from testSupport.harness.live_selection.category import PRODUCTION_STOP_CASE_ID
from testSupport.harness.live_selection.defaults.default_case_creating import (
    DefaultLiveCaseCreating,
)
from testSupport.harness.live_selection.discovery.module_loading import (
    LiveModuleLoading,
)

"""
solid-name: ProductionStopCaseDefinitionFactory
solid-category: unit-test
solid-description: Constructs default production-child Stop protocol invocations.
"""


class ProductionStopCaseDefinitionFactory(DefaultLiveCaseCreating):
    def __init__(self, modules: LiveModuleLoading) -> None:
        self._modules = modules

    def create(self, backend: str) -> LiveCaseDefinition | None:
        if backend != "codex":
            return None
        module = self._modules.load(
            "tests/integration-tests/hooks/stop/test_production_child_stop_live.py"
        )
        return LiveCaseDefinition(
            id=PRODUCTION_STOP_CASE_ID,
            category="live_protocol_debug",
            workflow=None,
            fixture=None,
            case_type=module.TestProductionChildStopLive,
            method="test_premature_stop_resumes_original_run",
        )
