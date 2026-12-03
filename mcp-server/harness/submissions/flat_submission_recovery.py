"""Builds retry results before later workflow execution can start."""

from harness.batch.batch_submission_target import BatchSubmissionTarget
from harness.flow.flat_retry_flow_next_result import FlatRetryFlowNextResult
from harness.flow.flow_next_result import FlowNextResult
from harness.run.active_run_location import ActiveRunLocation
from harness.run.event_replaying import EventReplaying
from harness.run.run_completion_checking import RunCompletionChecking
from harness.run.run_snapshot import RunSnapshot
from harness.step.step_instance import StepInstance
from harness.step.step_result_building import StepResultBuilding

"""
solid-name: FlatSubmissionRecovery
solid-category: service
solid-spec: [SPEC-079]
solid-description: Returns only unresolved presented results while a flat submission batch is incomplete.
"""


class FlatSubmissionRecovery:
    def __init__(
        self,
        event_replayer: EventReplaying,
        step_results: StepResultBuilding,
        completion_checker: RunCompletionChecking,
    ) -> None:
        self._event_replayer = event_replayer
        self._step_results = step_results
        self._completion_checker = completion_checker

    def retry(
        self,
        location: ActiveRunLocation,
        snapshot: RunSnapshot,
        ready: list[StepInstance],
        presented: list[BatchSubmissionTarget],
        *,
        include_instructions: bool,
    ) -> FlowNextResult | None:
        state = self._event_replayer.replay(location.events_path)
        pending_ids = {
            target.label
            for target in presented
            if target.instance_id not in state.completed_instances
            and target.instance_id not in state.skipped_instances
            and target.step_id not in state.completed
            and target.step_id not in state.skipped
        }
        if not pending_ids:
            return None
        terminal = self._completion_checker.check(
            location.base_dir,
            location.run_id,
            location.events_path,
            snapshot.flow_def,
            state,
        )
        if terminal is not None:
            return terminal
        pending = [step for step in ready if step.submission_id in pending_ids]
        if len(pending) != len(pending_ids):
            unavailable = sorted(
                pending_ids.difference(step.submission_id for step in pending)
            )
            return FlowNextResult(
                status="ready",
                error=f"Could not restore pending IDs from the current batch: {unavailable}.",
            )
        steps = self._step_results.build(pending, snapshot.flow_def, state)
        if len(steps) == len(presented) and not any(
            step.rejection_reason for step in steps
        ):
            return FlowNextResult(status="ready", steps=steps)
        return FlatRetryFlowNextResult(
            status="ready", steps=steps, include_instructions=include_instructions
        )
