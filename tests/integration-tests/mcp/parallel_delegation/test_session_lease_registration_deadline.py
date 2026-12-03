import pytest
from harness.delegation.session.session_lease_store_factory import (
    SessionLeaseStoreFactory,
)
from parallel_delegation.delegation_test_clock import DelegationTestClock
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)

"""
solid-name: TestSessionLeaseRegistrationDeadline
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Verifies the time boundary for registering a reserved session handoff.
"""


@pytest.mark.usefixtures("isolated_delegation_home")
class TestSessionLeaseRegistrationDeadline:
    @pytest.mark.parametrize(("elapsed", "registered"), [(9.5, True), (10, False)])
    def test_registration_uses_the_reservation_clock(
        self, tmp_path, elapsed, registered
    ):
        case = LinkedDelegationCaseFactory().make(tmp_path / "project", isolated=True)
        _, offers = case.execution.admit()
        clock = DelegationTestClock()
        leases = SessionLeaseStoreFactory().make(clock)
        lease = leases.reserve(case.root, offers[0]["delegation_id"], 1)

        assert lease is not None
        assert lease.deadline == clock() + 10
        clock.advance(elapsed)

        assert leases.register(case.root, lease.lease_id, 1) is registered
