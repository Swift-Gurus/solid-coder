"""Constructs the independent live-test context capabilities."""

import os

from testSupport.harness.session.claude_live_session_runner import (
    ClaudeLiveSessionRunner,
)
from testSupport.harness.session.codex_live_session_runner_factory import (
    CodexLiveSessionRunnerFactory,
)
from testSupport.harness.session.context.backend_selector import LiveBackendSelector
from testSupport.harness.session.context.context import LiveTestContext
from testSupport.harness.session.context.context_reading import LiveTestContextReading
from testSupport.harness.session.context.flow_instruction_formatter import (
    FlowInstructionFormatter,
)
from testSupport.harness.session.context.session_identity_reader import (
    SessionIdentityReader,
)

"""
solid-name: LiveTestContextFactory
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Constructs live-test session identity, flow formatting and backend capabilities.
"""


class LiveTestContextFactory:
    def make(self) -> LiveTestContextReading:
        backend = LiveBackendSelector(
            {
                "codex": CodexLiveSessionRunnerFactory().make,
                "claude": ClaudeLiveSessionRunner,
            },
            {
                "codex": "mcp__solid-coder-flow-engine__",
                "claude": "mcp__plugin_solid-coder_flow-engine__",
            },
        )
        return LiveTestContext(
            SessionIdentityReader(os.environ).identity,
            FlowInstructionFormatter().instructions,
            backend.backend,
        )
