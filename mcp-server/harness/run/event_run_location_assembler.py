from dataclasses import replace
from pathlib import Path

from harness.run.active_run_location import ActiveRunLocation
from harness.run.active_run_location_assembling import ActiveRunLocationAssembling
from harness.run.event_run_location_assembling import EventRunLocationAssembling

"""
solid-name: EventRunLocationAssembler
solid-category: adapter
solid-spec: [SPEC-080]
solid-description: Reconstructs a workflow run location while preserving the supplied event file.
"""


class EventRunLocationAssembler(EventRunLocationAssembling):
    def __init__(self, locations: ActiveRunLocationAssembling) -> None:
        self._locations = locations

    def from_events(
        self, run_id: str, events_path: str, base_dir: Path | None = None
    ) -> ActiveRunLocation:
        directory = Path(events_path).parent
        location = self._locations.assemble(
            run_id,
            base_dir if base_dir is not None else directory.parent,
            directory,
        )
        return replace(location, events_path=events_path)
