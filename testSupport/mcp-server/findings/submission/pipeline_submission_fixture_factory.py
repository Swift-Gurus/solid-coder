"""Constructs the real pipeline submission callable with unrelated boundaries mocked."""

import os
from collections.abc import Callable
from pathlib import Path
from unittest.mock import Mock, patch

from pipeline.application_bootstrapper_factory import ApplicationBootstrapperFactory

"""
solid-name: PipelineSubmissionFixtureFactory
solid-category: unit-test
solid-description: Constructs isolated pipeline submission operations for review context validation tests.
"""


class PipelineSubmissionFixtureFactory:
    def __init__(self, plugin_root: Path) -> None:
        self._plugin_root = plugin_root

    def make(self, session_type: str = "health_check") -> Callable[[str, object], dict]:
        with patch.dict(os.environ, {"SOLID_CODER_SESSION_TYPE": session_type}):
            factory = ApplicationBootstrapperFactory(
                plugin_root=self._plugin_root,
                skills_root=self._plugin_root / "skills",
                flow_run_creator=Mock(),
                flow_renderer_creator=Mock(),
                skill_runner=Mock(),
                result_formatter=Mock(),
                collector=Mock(),
                check_severity=Mock(),
                context_loader=Mock(),
                output_validator=Mock(),
                search=Mock(),
            )
            return factory.make_tool_callables().build()["submit_batch_findings"]
