"""Runs the production workflow runner inside the shared capture lifecycle."""

from pathlib import Path

from production_child.session_runners_creating import WorkflowSessionRunnersCreating

from testSupport.harness.session.codex.session_executing import CodexSessionExecuting
from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: ProductionWorkflowExecution
solid-category: unit-test
solid-description: Executes captured production workflow reviews.
"""


class ProductionWorkflowExecution(CodexSessionExecuting):
    def __init__(self, run_id: str, runners: WorkflowSessionRunnersCreating) -> None:
        self._run_id = run_id
        self._runners = runners

    def execute(
        self,
        request: LiveSessionRequest,
        environment: dict[str, str],
        result_path: Path,
        artifacts: Path,
    ) -> str:
        runner = self._runners.make(request, environment, artifacts).make(self._run_id)
        result = runner.run(request.prompt, timeout=request.timeout)
        if result is None:
            raise RuntimeError("Production workflow child returned no final output")
        result_path.write_text(result)
        return (artifacts / "codex-events.jsonl").read_text()
