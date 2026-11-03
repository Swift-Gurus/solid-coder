"""Verifies nested catalog workflow composition."""

import unittest
from collections.abc import Callable
from pathlib import Path

from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: CatalogEventAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies nested workflow composition and child session ownership.
"""


class CatalogEventAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        read: Callable[[Path], list[dict]],
        ownership: Callable[[LiveSessionResult, list[dict]], None],
    ) -> None:
        self._assertions = assertions
        self._read = read
        self._ownership = ownership

    def verify(self, runs_directory: Path, session: LiveSessionResult) -> None:
        runs = [self._read(path) for path in runs_directory.glob("*/events.jsonl")]
        self._assertions.assertEqual(
            len(runs),
            1,
            f"Expected one flow run. Session output: {session.final_output}",
        )
        events = next(
            (
                events
                for events in runs
                if events and events[0].get("flow") == "e2e_catalog_combined"
            ),
            None,
        )
        self._assertions.assertIsNotNone(
            events, "No event log found for flow 'e2e_catalog_combined'"
        )
        completed = [
            event for event in events if event.get("event") == "step_completed"
        ]
        self._assertions.assertEqual(
            [event.get("step_id", event.get("instance_id")) for event in completed],
            [
                "first.process.structured_script",
                "first.process.inline_command",
                "second.process.structured_script",
                "second.process.inline_command",
                "first.verify_existing",
                "second.verify_existing",
                "confirm_combined",
            ],
        )
        event_types = {event.get("event") for event in events}
        self._assertions.assertFalse(
            event_types & {"step_attempt_failed", "step_rejected", "run_failed"}
        )
        self._assertions.assertEqual(events[-1].get("event"), "run_completed")
        for step_id, output_name in [
            ("first.verify_existing", "existing"),
            ("second.verify_existing", "existing"),
            ("confirm_combined", "combined"),
        ]:
            event = next(
                event for event in completed if event.get("step_id") == step_id
            )
            self._assertions.assertEqual(event["outputs"][output_name], True)
        self._ownership(session, events)
