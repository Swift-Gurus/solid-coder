"""
solid-description: Authorizes prospective source writes through health review.
solid-category: service
solid-tags: [hook]
"""

from file_name_resolving import FileNameResolving
from gate_protocols import (
    ContentSimulating,
    HealthGateChecking,
)
from hooks.support.hook_utils import GateHandling

"""
solid-name: WriteGateCoordinator
solid-category: service
solid-description: Authorizes prospective source writes through health review.
solid-tags: [hook]
"""


class WriteGateCoordinator:
    """Reviews prospective content before allowing a write."""

    def __init__(
        self,
        health_gate: HealthGateChecking,
        simulator: ContentSimulating,
        gate: GateHandling,
        file_name_resolver: FileNameResolving,
    ) -> None:
        self._health_gate = health_gate
        self._simulator = simulator
        self._gate = gate
        self._file_name_resolver = file_name_resolver

    def run(
        self,
        tool_name: str,
        tool_input: dict,
        file_path: str,
        language: str,
        session_id: str,
        cwd: str = "",
    ) -> None:
        simulation = self._simulator.simulate(tool_name, tool_input)
        content = simulation.content
        file_name = self._file_name_resolver.resolve(file_path)
        run_health = not simulation.low_risk
        if not run_health:
            self._gate.allow()
            return
        self._gate.log(f"INVOKE {file_name}: health=True")
        if not self._health_gate.check(
            content, file_path, language, session_id, self._gate, file_name, cwd
        ):
            return
        self._gate.log(f"CLEAN {file_name}")
        self._gate.allow()
