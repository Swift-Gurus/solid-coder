import json
import sys
from pathlib import Path

import pytest
from parallel_delegation.initial_native_frontier_fixture_factory import (
    InitialNativeFrontierFixtureFactory,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess
from parallel_delegation.linked_process_environment import isolated_linked_processes

_REPOSITORY = Path(__file__).resolve().parents[4]
sys.path.insert(
    0, str(_REPOSITORY / "testSupport" / "integration-tests" / "hooks" / "stop")
)
from stop_process_client import StopProcessClient

"""
solid-name: TestFlatRetryDriver
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that an early flat retry adopts the session driving an isolated owner.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestFlatRetryDriver:
    def test_stop_checks_the_driver_of_an_early_flat_retry(self, tmp_path):
        project = tmp_path / "project"
        fixture = InitialNativeFrontierFixtureFactory().make(project, plain=False)
        started = json.loads(fixture.start())
        driver = LinkedFlowProcess(project, "retry-driver")
        stop = StopProcessClient(project, _REPOSITORY, "retry-driver")

        retry = driver.call("flow_next", {"run_id": started["run_id"]})

        assert retry["status"] == "ready"
        assert not retry.get("delegations")
        assert stop.stop(None).get("decision") == "block"
