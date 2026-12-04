"""Verifies client-visible workflow initialization and first-frontier rendering."""

import json

import pytest
from parallel_delegation.initial_native_frontier_fixture_factory import (
    InitialNativeFrontierFixtureFactory,
)
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestNativeDispatchRendering
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that structured native offers appear alongside ordinary local workflow instructions.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestNativeDispatchRendering:
    def test_structured_flat_frontier_provides_a_sibling_start_call(self, tmp_path):
        fixture = InitialNativeFrontierFixtureFactory().make(
            tmp_path / "project", plain=False
        )

        response = json.loads(fixture.start())

        assert "Work on the parent independently." in response["instructions"]
        assert "delegation_id" not in response["instructions"]
        assert len(response["delegations"]) == 1
        offer = response["delegations"][0]
        assert offer["tool"] == "flow_start"
        assert set(offer["arguments"]) == {"flow", "isolated", "delegation_id"}
        assert offer["arguments"]["isolated"] is True
