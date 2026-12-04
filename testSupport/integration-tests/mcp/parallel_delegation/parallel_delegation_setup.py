"""Builds the shared offline parallel review fixture."""

import pytest
from harness.run.event_replayer import EventParser
from parallel_delegation.delegation_start_assertions import DelegationStartAssertions
from parallel_delegation.parallel_delegation_dispatch import ParallelDelegationDispatch
from parallel_delegation.parallel_delegation_driver import ParallelDelegationDriver
from parallel_delegation.parallel_delegation_frontier import ParallelDelegationFrontier
from parallel_delegation.parallel_delegation_harness import ParallelDelegationHarness
from parallel_delegation.parallel_delegation_join import ParallelDelegationJoin
from parallel_delegation.parallel_delegation_offers import ParallelDelegationOffers
from parallel_delegation.parallel_delegation_outcome import ParallelDelegationOutcome
from parallel_delegation.parallel_delegation_polling import ParallelDelegationPolling
from parallel_delegation.parallel_delegation_readiness import (
    ParallelDelegationReadiness,
)
from parallel_delegation.parallel_inline_review import ParallelInlineReview
from parallel_delegation.review_script import DelegationReviewScript
from parallel_delegation.waiting_assertions import DelegationWaitingAssertions

from testSupport.harness.workflow.event_reader import FlowRunEventReader


@pytest.fixture
def workflow_harness(tmp_path):
    script = DelegationReviewScript()
    offers = ParallelDelegationOffers(DelegationStartAssertions().check)
    waiting = DelegationWaitingAssertions(require_polling_interval=True)
    return ParallelDelegationHarness(
        root=tmp_path,
        script=script,
        read_events=FlowRunEventReader(EventParser()).read,
        offers=offers,
        frontier=ParallelDelegationFrontier(
            offers.assert_start_calls, ParallelDelegationReadiness().check
        ),
        dispatch=ParallelDelegationDispatch(),
        inline=ParallelInlineReview(script),
        waiting=waiting,
        join=ParallelDelegationJoin(),
        driver=ParallelDelegationDriver(script),
        polling=ParallelDelegationPolling(waiting),
        outcome=ParallelDelegationOutcome(script),
    )
