from pathlib import Path

from harness.delegation.delegation_record import DelegationRecord
from harness.delegation.session.linked_session_running import LinkedSessionRunning
from harness.delegation.session.registered_linked_session_backends import (
    LinkedSessionBackendSelecting,
)
from health.config.solid_coder_config_loader import SolidCoderConfigLoading

"""
solid-name: ConfiguredLinkedSessionRunner
solid-category: service
solid-spec: [SPEC-080]
solid-description: Runs an issued workflow with the project's configured linked session backend.
"""


class ConfiguredLinkedSessionRunner(LinkedSessionRunning):
    def __init__(
        self,
        configuration: SolidCoderConfigLoading,
        backends: LinkedSessionBackendSelecting,
    ) -> None:
        self._configuration = configuration
        self._backends = backends

    def run(self, project: Path, record: DelegationRecord, prompt: str) -> str | None:
        config = self._configuration.load(cwd=project)
        backend = self._backends.select(config.llm.backend)
        return backend.run(project, record.attempt.child_run_id, prompt, config)
