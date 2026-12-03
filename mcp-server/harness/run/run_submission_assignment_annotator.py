"""Attaches persisted submission addresses to ready workflow instances."""

from dataclasses import replace
from pathlib import Path
from typing import Protocol, TypeVar

from harness.batch.batch_submission_target import BatchSubmissionTarget
from harness.flow.flow_def import FlowDef
from harness.flow.flow_submission_format import FlowSubmissionFormat
from harness.run.run_metadata import RunMetadata
from harness.run.run_metadata_persisting import RunMetadataPersisting
from harness.step.ready_step_selecting import ReadyStepSelecting
from harness.step.sibling_batch_step_selecting import SiblingBatchStepSelecting
from harness.step.step_instance import StepInstance
from harness.step.step_result import StepResult
from harness.step.step_result_building import StepResultBuilding

StepT = TypeVar("StepT", StepInstance, StepResult)


"""
solid-name: RunSubmissionAssignmentAnnotating
solid-category: abstraction
solid-spec: [SPEC-068]
solid-description: Contract for attaching stable run-scoped submission addresses to ready workflow steps.
"""


class RunSubmissionAssignmentAnnotating(Protocol):
    def annotate(self, run_dir: Path, steps: list[StepResult]) -> list[StepResult]: ...

    def restore(
        self,
        run_dir: Path,
        metadata: RunMetadata,
        steps: list[StepInstance],
        flow_def: FlowDef,
    ) -> tuple[RunMetadata, list[StepInstance]]: ...


"""
solid-name: RunSubmissionAssignmentAnnotator
solid-category: service
solid-spec: [SPEC-068]
solid-description: Retains stable short submission addresses across workflow phases, partial retries, and restarts.
"""


class RunSubmissionAssignmentAnnotator(RunSubmissionAssignmentAnnotating):
    def __init__(
        self,
        metadata_store: RunMetadataPersisting,
        ready_selector: ReadyStepSelecting,
        sibling_selector: SiblingBatchStepSelecting,
        step_results: StepResultBuilding,
    ) -> None:
        self._metadata_store = metadata_store
        self._ready_selector = ready_selector
        self._sibling_selector = sibling_selector
        self._step_results = step_results

    def annotate(self, run_dir: Path, steps: list[StepResult]) -> list[StepResult]:
        metadata = self._metadata_store.read(run_dir)
        if metadata.submission_format is FlowSubmissionFormat.NESTED:
            return steps
        targets = list(metadata.submission_targets)
        labels = {target.instance_id: target.label for target in targets}
        for step in steps:
            if step.instance_id not in labels:
                target = BatchSubmissionTarget(
                    label=f"a{len(targets) + 1}",
                    instance_id=step.instance_id,
                    step_id=step.step_id,
                )
                targets.append(target)
                labels[step.instance_id] = target.label
        annotated = self._attach(steps, labels)
        updated = replace(
            metadata,
            submission_targets=targets,
            presented_submission_ids=self._presented(annotated),
        )
        if updated != metadata:
            self._metadata_store.write(run_dir, updated)
        return annotated

    def restore(
        self,
        run_dir: Path,
        metadata: RunMetadata,
        steps: list[StepInstance],
        flow_def: FlowDef,
    ) -> tuple[RunMetadata, list[StepInstance]]:
        if metadata.submission_format is FlowSubmissionFormat.NESTED:
            return metadata, steps
        if metadata.presented_submission_ids is None:
            known = {
                target.instance_id: target.label
                for target in metadata.submission_targets
            }
            results = self._step_results.build(self._attach(steps, known), flow_def)
            metadata = replace(
                metadata, presented_submission_ids=self._presented(results)
            )
            self._metadata_store.write(run_dir, metadata)
        labels = {
            target.instance_id: target.label
            for target in metadata.presented_targets or ()
        }
        annotated = self._attach(steps, labels)
        # The first ready instance selects the decoder. Unlabeled siblings still
        # count when the output recorder determines whether a parent step is done.
        return metadata, sorted(annotated, key=lambda step: step.submission_id is None)

    def _presented(self, steps: list[StepResult]) -> tuple[str, ...]:
        selected = self._ready_selector.select(steps)
        if selected is None:
            return ()
        return tuple(
            step.submission_id
            for step in self._sibling_selector.select(selected, steps)
            if step.submission_id is not None
        )

    def _attach(self, steps: list[StepT], labels: dict[str, str]) -> list[StepT]:
        return [
            replace(step, submission_id=labels.get(step.instance_id)) for step in steps
        ]
