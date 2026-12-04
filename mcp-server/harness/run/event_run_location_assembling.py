from pathlib import Path
from typing import Protocol

from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: EventRunLocationAssembling
solid-category: abstraction
solid-spec: [SPEC-080]
solid-description: Contract for reconstructing a workflow run location from its events file.
"""


class EventRunLocationAssembling(Protocol):
    def from_events(
        self, run_id: str, events_path: str, base_dir: Path | None = None
    ) -> ActiveRunLocation: ...
