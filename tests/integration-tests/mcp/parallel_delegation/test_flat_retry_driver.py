import json
import sys
from pathlib import Path

from parallel_delegation.initial_native_frontier_fixture import (
    InitialNativeFrontierFixture,
)
from parallel_delegation.linked_flow_process import LinkedFlowProcess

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


class TestFlatRetryDriver:
    def test_stop_checks_the_driver_of_an_early_flat_retry(self, tmp_path, monkeypatch):
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
        monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)
        project = tmp_path / "project"
        fixture = InitialNativeFrontierFixture(project, plain=False)
        started = json.loads(fixture.start())
        driver = LinkedFlowProcess(project, "retry-driver")
        stop = StopProcessClient(project, _REPOSITORY, "retry-driver")

        retry = driver.call("flow_next", {"run_id": started["run_id"]})

        assert retry["status"] == "ready"
        assert not retry.get("delegations")
        assert stop.stop(None).get("decision") == "block"
