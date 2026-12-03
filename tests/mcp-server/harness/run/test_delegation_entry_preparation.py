from unittest.mock import Mock, call

from harness.delegation.delegation_entry_preparer import DelegationEntryPreparer
from harness.models import FlowDef
from harness.run.active_run_location import ActiveRunLocation

"""
solid-name: TestDelegationEntryPreparation
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the ordering and identity of delegation preparation for a known workflow run.
"""


class TestDelegationEntryPreparation:
    def test_reconciles_before_adopting_the_known_owner(self, tmp_path):
        services = Mock()
        location = ActiveRunLocation(
            "child-run",
            tmp_path,
            tmp_path / "assignment",
            str(tmp_path / "assignment" / "events.jsonl"),
            str(tmp_path / "assignment" / "workflow.yaml"),
        )
        flow = FlowDef(name="Example", max_turns=10, steps=[])
        entry = DelegationEntryPreparer(services.settlement, services.drivers)

        entry.prepare(location, flow)

        assert services.mock_calls == [
            call.settlement.reconcile(location.run_id, location.events_path, flow),
            call.drivers.adopt(location),
        ]
