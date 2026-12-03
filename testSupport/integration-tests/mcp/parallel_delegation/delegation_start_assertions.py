"""Checks the shared contract of a delegated workflow start call."""

"""
solid-name: DelegationStartAssertions
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that delegated work carries an isolated start and an assigned token without caller-supplied parameters.
"""


class DelegationStartAssertions:
    def check(self, call: dict) -> None:
        arguments = call["arguments"]
        assert call["tool"] == "flow_start"
        assert arguments["isolated"] is True
        assert arguments["delegation_id"]
        assert "params" not in arguments
