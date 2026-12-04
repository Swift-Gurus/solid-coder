"""Verifies that a generic delegation batch asks its owner to acknowledge admission."""

"""
solid-name: GenericDelegationAcknowledgement
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the owner's acknowledgement after admission of a generic workflow batch.
"""


class GenericDelegationAcknowledgement:
    def check(self, ready):
        assert ready.get("error") is None, ready
        assert [step["step_id"] for step in ready["steps"]] == ["acknowledge_batch"]
