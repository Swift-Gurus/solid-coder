from pathlib import Path
from typing import Protocol

"""
solid-name: LiveGateWorkflowFindingsVerifying
solid-category: abstraction
solid-description: Contract for verifying persisted workflow gate findings.
"""


class LiveGateWorkflowFindingsVerifying(Protocol):
    def verify(self, directory: Path, denial: str) -> None: ...


"""
solid-name: LiveGateLegacyFindingsVerifying
solid-category: abstraction
solid-description: Contract for verifying persisted legacy gate findings.
"""


class LiveGateLegacyFindingsVerifying(Protocol):
    def verify_legacy(self) -> None: ...


"""
solid-name: LiveGateFindingsVerifying
solid-category: abstraction
solid-description: Contract composing workflow and legacy gate findings verification.
"""


class LiveGateFindingsVerifying(
    LiveGateWorkflowFindingsVerifying, LiveGateLegacyFindingsVerifying, Protocol
):
    pass
