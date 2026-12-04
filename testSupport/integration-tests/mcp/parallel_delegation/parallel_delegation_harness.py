"""Groups collaborators for offline parallel review workflow cases."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from parallel_delegation.parallel_delegation_dispatch import ParallelDelegationDispatch
from parallel_delegation.parallel_delegation_driver import ParallelDelegationDriver
from parallel_delegation.parallel_delegation_frontier import ParallelDelegationFrontier
from parallel_delegation.parallel_delegation_join import ParallelDelegationJoin
from parallel_delegation.parallel_delegation_offers import ParallelDelegationOffers
from parallel_delegation.parallel_delegation_outcome import ParallelDelegationOutcome
from parallel_delegation.parallel_delegation_polling import ParallelDelegationPolling
from parallel_delegation.parallel_inline_review import ParallelInlineReview
from parallel_delegation.review_script import DelegationReviewScript
from parallel_delegation.waiting_assertions import DelegationWaitingAssertions

"""
solid-name: ParallelDelegationHarness
solid-category: model
solid-spec: [SPEC-080]
solid-description: Groups the collaborators for verifying parallel review workflow cases.
"""


@dataclass(frozen=True)
class ParallelDelegationHarness:
    root: Path
    script: DelegationReviewScript
    read_events: Callable[[Path], list[dict]]
    offers: ParallelDelegationOffers
    frontier: ParallelDelegationFrontier
    dispatch: ParallelDelegationDispatch
    inline: ParallelInlineReview
    waiting: DelegationWaitingAssertions
    join: ParallelDelegationJoin
    driver: ParallelDelegationDriver
    polling: ParallelDelegationPolling
    outcome: ParallelDelegationOutcome
