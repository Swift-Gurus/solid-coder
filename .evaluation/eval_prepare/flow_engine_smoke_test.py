"""Starts the flow engine inside the built image and checks it answers."""

from pathlib import Path

from eval_prepare.container_running import ContainerRunning
from eval_prepare.prepare_error import PrepareError
from eval_prepare.smoke_test_reply_checker import SmokeTestReplyChecker
from eval_prepare.smoke_test_requests import SmokeTestRequests

SERVER_COMMAND = ["python3.12", "/opt/solid-coder/mcp-server/flow_engine/server.py"]
WORKING_DIRECTORY = "/workspace"

"""
solid-name: FlowEngineSmokeTest
solid-category: service
solid-description: Proves a prepared environment can start a flow by exercising the server in a throwaway container.
"""


class FlowEngineSmokeTest:
    def __init__(
        self,
        container: ContainerRunning,
        requests: SmokeTestRequests,
        checker: SmokeTestReplyChecker,
    ) -> None:
        self._container = container
        self._requests = requests
        self._checker = checker

    def run(self, context: Path) -> None:
        image = self._container.build_image(context)
        try:
            output = self._container.run_with_input(
                image, SERVER_COMMAND, WORKING_DIRECTORY, self._requests.render()
            )
        finally:
            self._container.remove_image(image)
        reason = self._checker.failure(output)
        if reason:
            raise PrepareError(f"smoke test failed: {reason}")
