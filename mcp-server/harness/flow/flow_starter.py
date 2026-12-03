"""
solid-name: FlowStarter
solid-category: service
solid-spec: [SPEC-031]
solid-description: Starts a flow run and returns its initial ready steps or terminal outcome.
"""

from __future__ import annotations

from dataclasses import replace

from harness.delegation.delegated_flow_initializing import DelegatedFlowInitializing
from harness.execution.execution_and_readiness_coordinating import (
    ExecutionAndReadinessCoordinating,
)
from harness.flow.flow_init import FlowInit
from harness.flow.flow_initializing import FlowInitializing
from harness.flow.flow_start_result import FlowStartResult
from harness.flow.flow_start_result_building import FlowStartResultBuilding
from harness.flow.flow_starting import FlowStarting
from harness.flow.flow_validation_error import FlowValidationError
from harness.run.run_submission_assignment_annotator import (
    RunSubmissionAssignmentAnnotating,
)
from harness.storage.run_locking import RunLocking
from review.linked_review_prompt_augmenter import LinkedReviewPromptAugmenting


class FlowStarter(FlowStarting):
    """
    solid-description: Starts a flow run and returns its initial ready steps or terminal outcome.
    solid-category: service
    """

    def __init__(
        self,
        initializer: FlowInitializing,
        execution_and_readiness_coordinator: ExecutionAndReadinessCoordinating,
        result_builder: FlowStartResultBuilding,
        submission_assignments: RunSubmissionAssignmentAnnotating,
        linked_initializer: DelegatedFlowInitializing | None = None,
        run_locks: RunLocking | None = None,
        review_prompts: LinkedReviewPromptAugmenting | None = None,
    ) -> None:
        self._initializer = initializer
        self._execution_and_readiness_coordinator = execution_and_readiness_coordinator
        self._result_builder = result_builder
        self._submission_assignments = submission_assignments
        self._linked_initializer = linked_initializer
        self._run_locks = run_locks
        self._review_prompts = review_prompts

    def flow_start(
        self,
        flow: str,
        params: dict | None = None,
        isolated: bool = False,
        delegation_id: str | None = None,
    ) -> FlowStartResult:
        if delegation_id is None:
            init = self._initializer.initialize(flow, params or {}, isolated)
            return self._start(init, params or {}, isolated)
        if self._linked_initializer is None or self._run_locks is None:
            raise FlowValidationError("Linked workflow starts are unavailable")
        init = self._linked_initializer.initialize(
            flow, delegation_id, isolated, params
        )
        with self._run_locks.lock(init.location.run_dir / ".run.lock"):
            return self._start(init, init.bound_params or {}, isolated)

    def _start(self, init: FlowInit, params: dict, isolated: bool) -> FlowStartResult:
        outcome = self._execution_and_readiness_coordinator.coordinate(
            init.effective_base_dir,
            init.location.run_id,
            init.location.events_path,
            init.flow_def,
            params,
        )
        result = self._result_builder.build(init.location.run_id, outcome, isolated)
        if init.bound_params is not None and self._review_prompts is not None:
            result = replace(
                result,
                steps=self._review_prompts.augment(init.flow_def, params, result.steps),
            )
        return replace(
            result,
            steps=self._submission_assignments.annotate(
                init.location.run_dir, result.steps
            ),
        )
