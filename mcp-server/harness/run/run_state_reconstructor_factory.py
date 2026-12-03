"""Assembles the production run-state reconstruction pipeline."""

from harness.attempt.attempt_failed_transition import AttemptFailedTransition
from harness.condition.comparison_condition_parser import ComparisonConditionParser
from harness.condition.composition_condition_parser import CompositionConditionParser
from harness.condition.condition_parser import ConditionParser
from harness.execution.turn_counted_transition import TurnCountedTransition
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.operation.comparison_operation_parser import ComparisonOperationParser
from harness.run.run_started_transition import RunStartedTransition
from harness.run.run_state_builder import RunStateBuilder
from harness.run.run_state_event_router import RunStateEventRouter
from harness.run.run_state_reconstructor import RunStateReconstructor
from harness.run.run_status_transition import RunStatusTransition
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.step.step_completed_event import StepCompletedEvent
from harness.step.step_completed_transition import StepCompletedTransition
from harness.step.step_instance_output_aggregator import StepInstanceOutputAggregator
from harness.step.step_outputs_builder import StepOutputsBuilder
from harness.step.step_rejected_transition import StepRejectedTransition
from harness.step.step_skipped_transition import StepSkippedTransition
from harness.step.step_started_transition import StepStartedTransition
from harness.workflow.workflow_condition_evaluated_transition import (
    WorkflowConditionEvaluatedTransition,
)
from harness.workflow.workflow_expression_parser import WorkflowExpressionParser


def make_run_state_reconstructor() -> RunStateReconstructor:
    attempt_failed = AttemptFailedTransition()
    error_factory = FlowValidationErrorFactory()
    condition_parser = ConditionParser(
        composition_parser=CompositionConditionParser(),
        comparison_parser=ComparisonConditionParser(
            expression_parser=WorkflowExpressionParser(),
            operation_parser=ComparisonOperationParser(error_factory),
        ),
    )
    return RunStateReconstructor(
        state_builder=RunStateBuilder(),
        event_router=RunStateEventRouter(
            transitions={
                "run_started": RunStartedTransition(),
                "step_started": StepStartedTransition(),
                "step_completed": StepCompletedTransition(
                    event_decoder=PydanticModelDecoder(
                        model_type=StepCompletedEvent,
                    ),
                    step_outputs_builder=StepOutputsBuilder(),
                    output_aggregator=StepInstanceOutputAggregator(),
                ),
                "step_skipped": StepSkippedTransition(
                    condition_parser=condition_parser,
                ),
                "workflow_condition_evaluated": WorkflowConditionEvaluatedTransition(
                    condition_parser=condition_parser,
                ),
                "turn_counted": TurnCountedTransition(),
                "run_completed": RunStatusTransition(status="done"),
                "run_timed_out": RunStatusTransition(status="timed_out"),
                "run_cancelled": RunStatusTransition(status="cancelled"),
                "step_attempt_failed": attempt_failed,
                "step_rejected": StepRejectedTransition(
                    attempt_transition=attempt_failed
                ),
                "run_failed": RunStatusTransition(status="failed"),
            }
        ),
    )
