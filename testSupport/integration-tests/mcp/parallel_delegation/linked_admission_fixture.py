"""Prepares a linked workflow owner that accepted its admission step."""

import pytest
from parallel_delegation.linked_delegation_case_factory import (
    LinkedDelegationCaseFactory,
)


@pytest.fixture
def acknowledged_linked_case(tmp_path):
    case = LinkedDelegationCaseFactory().make(tmp_path / "project", isolated=True)
    parent, offers = case.execution.admit()
    case.execution.acknowledge(parent)
    return case, parent, offers
