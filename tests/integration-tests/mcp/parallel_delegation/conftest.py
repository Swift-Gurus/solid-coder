"""Registers the shared opt-in environment fixture for delegation tests."""

from functools import partial
from pathlib import Path

import pytest
from harness.run.event_replayer import EventParser
from parallel_delegation.bundled_review_parity_case_factory import (
    BundledReviewParityCaseFactory,
)
from parallel_delegation.linked_process_environment import (
    isolated_delegation_home,
)
from parallel_delegation.parallel_delegation_setup import workflow_harness

from testSupport.harness.workflow.event_reader import FlowRunEventReader

__all__ = ["isolated_delegation_home", "workflow_harness"]


@pytest.fixture
def bundled_review_case(tmp_path):
    return partial(
        BundledReviewParityCaseFactory().make,
        tmp_path / "project",
        Path(__file__).resolve().parents[4],
        FlowRunEventReader(EventParser()).read,
    )
