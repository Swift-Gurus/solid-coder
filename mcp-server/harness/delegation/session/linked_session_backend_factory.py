from collections.abc import Callable
from functools import partial

from harness.delegation.session.mcp_linked_session_backend import (
    McpLinkedSessionBackend,
)
from harness.delegation.session.registered_linked_session_backends import (
    RegisteredLinkedSessionBackends,
)
from harness.delegation.session.unavailable_linked_session_backend import (
    UnavailableLinkedSessionBackend,
)
from harness.delegation.subagent.subagent_host_capability import CLAUDE_WORKFLOW_AGENT
from harness.session.session_delegate_runner import WORKFLOW_MCP_TOOLS
from hc_runner_factory import make_claude_strategy, make_codex_strategy

"""
solid-name: LinkedSessionBackendFactory
solid-category: factory
solid-spec: [SPEC-080]
solid-description: Provides configured backends for linked workflow sessions and their native capabilities.
"""


class LinkedSessionBackendFactory:
    def make(
        self, mcp_configuration: Callable[[dict[str, str]], str]
    ) -> RegisteredLinkedSessionBackends:
        configured = partial(
            McpLinkedSessionBackend, mcp_configuration, allowed_tools=WORKFLOW_MCP_TOOLS
        )
        default = configured(make_claude_strategy, "")
        return RegisteredLinkedSessionBackends(
            {
                "claude": configured(
                    make_claude_strategy,
                    f"For native launches, use Agent with subagent_type {CLAUDE_WORKFLOW_AGENT}.\n\n",
                ),
                "codex": configured(make_codex_strategy, ""),
                "local": UnavailableLinkedSessionBackend(
                    "Configured local backend does not expose workflow MCP execution"
                ),
            },
            default,
        )
