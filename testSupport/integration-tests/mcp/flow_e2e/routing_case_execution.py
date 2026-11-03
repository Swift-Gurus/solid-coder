"""Coordinates flow routing execution and persisted-result verification."""

from collections.abc import Callable
from pathlib import Path

from flow_e2e.classification_case import ClassificationCase

"""
solid-name: FlowRoutingCaseExecution
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Coordinates flow routing execution and persisted-result verification.
"""


class FlowRoutingCaseExecution:
    def __init__(
        self,
        execute: Callable[[Path, list[str]], list[dict]],
        verify: Callable[[list[dict], ClassificationCase], None],
    ) -> None:
        self._execute = execute
        self._verify = verify

    def run(self, workflow_path: Path, case: ClassificationCase) -> None:
        events = self._execute(
            workflow_path,
            prohibited_prompt_fragments=[case.text, case.expected_sentence],
        )
        self._verify(events, case)
