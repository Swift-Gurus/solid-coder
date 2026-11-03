"""Verifies child-session ownership of persisted model events."""

import unittest

from testSupport.harness.session.live_session_result import LiveSessionResult

"""
solid-name: FlowSessionOwnershipAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies persisted model events belong exclusively to the child session.
"""


class FlowSessionOwnershipAssertions:
    def __init__(self, assertions: unittest.TestCase, parent_session_id: str) -> None:
        self._assertions = assertions
        self._parent = parent_session_id

    def verify_events(self, session: LiveSessionResult, events: list[dict]) -> None:
        model_session_ids = {
            event.get("session_id")
            for event in events
            if event.get("event") == "session_step_recorded"
            and event.get("session_id") != "engine"
        }
        self._assertions.assertNotEqual(session.session_id, self._parent)
        self._assertions.assertEqual(model_session_ids, {session.session_id})
