"""Executes a prepared workflow case through the existing workflow harness."""

"""
solid-name: LiveWorkflowExecution
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Executes prepared live workflow review cases.
"""


class LiveWorkflowExecution:
    def __init__(self, case) -> None:
        self._case = case

    def run(self) -> None:
        self._case.assertions.test_workflow_satisfies_its_live_contract()
