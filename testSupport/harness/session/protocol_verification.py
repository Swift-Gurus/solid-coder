"""Invokes the selected protocol check from the assembled expectation mapping."""

from collections.abc import Callable, Mapping

from testSupport.harness.session.protocol_checking import LiveProtocolChecking

"""
solid-name: LiveProtocolVerification
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies selected live protocol scenarios against their expected behavior.
"""


class LiveProtocolVerification(LiveProtocolChecking):
    def __init__(self, checks: Mapping[str, Callable[[], None]]) -> None:
        self._checks = checks

    def verify(self, scenario: str) -> None:
        self._checks[scenario]()
