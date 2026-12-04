import pytest
from harness.delegation.delegation_database import DelegationDatabase
from parallel_delegation.linked_process_environment import isolated_linked_processes

"""
solid-name: TestTerminalDriverRetirement
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies that terminal workflow progression removes the isolated owner's driver associations.
"""


@pytest.mark.usefixtures(isolated_linked_processes.__name__)
class TestTerminalDriverRetirement:
    def test_completing_the_linked_owner_retires_its_driver(
        self, acknowledged_linked_case
    ):
        case, parent, offers = acknowledged_linked_case
        database = DelegationDatabase()
        with database.open(case.root) as connection:
            assert (
                connection.execute(
                    "SELECT 1 FROM delegation_drivers WHERE owner_id = ?", (parent,)
                ).fetchone()
                is not None
            )
        for offer in offers:
            case.children.complete_child(offer)
        summary = case.parent.call("flow_next", {"run_id": parent})
        [step] = summary["steps"]

        finished = case.parent.call(
            "flow_next",
            {
                "run_id": parent,
                "outputs": {step["instance_id"]: {"report_ready": True}},
            },
        )

        assert finished["status"] == "done"
        with database.open(case.root) as connection:
            assert (
                connection.execute(
                    "SELECT 1 FROM delegation_drivers WHERE owner_id = ?", (parent,)
                ).fetchone()
                is None
            )
