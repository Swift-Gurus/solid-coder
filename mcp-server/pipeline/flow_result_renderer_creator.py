"""Creates the configured production flow result renderer."""

from dataclasses import replace
from json import loads

from harness.aggregate.aggregate_applicability_renderer import (
    AggregateApplicabilityRenderer,
)
from harness.aggregate.aggregate_instruction_group_factory import (
    AggregateInstructionGroupFactory,
)
from harness.aggregate.aggregate_instruction_grouper import AggregateInstructionGrouper
from harness.aggregate.aggregate_step_schema_builder import AggregateStepSchemaBuilder
from harness.concurrency.subagent_delegator import SubagentDelegator
from harness.delegation.subagent.native_subagent_launch_instructions import (
    NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS,
)
from harness.execution.terminal_message_resolver import TerminalMessageResolver
from harness.flow.completion_wait_result_renderer import CompletionWaitResultRenderer
from harness.flow.flow_result_json_renderer import FlowResultJsonRenderer
from harness.flow.flow_result_renderer import FlowResultRenderer
from harness.flow.flow_result_renderer_selector import FlowResultRendererSelector
from harness.flow.flow_result_rendering import FlowResultRendering
from harness.flow.json_delegation_wait_response import JsonDelegationWaitResponse
from harness.flow.text_delegation_wait_response import TextDelegationWaitResponse
from harness.schema.output_spec_schema_serializer import OutputSpecSchemaSerializer
from harness.schema.strict_object_schema_builder import StrictObjectSchemaBuilder
from harness.step.authored_instruction_matcher import AuthoredInstructionMatcher
from harness.step.batch_step_renderer_factory import BatchStepRendererFactory
from harness.step.first_ready_step_selector import FirstReadyStepSelector
from harness.step.sibling_batch_step_selector_factory import (
    SiblingBatchStepSelectorFactory,
)
from harness.step.single_step_renderer import SingleStepRenderer
from harness.step.step_formatter import StepFormatter
from harness.step.step_renderer import StepRenderer
from harness.submissions.flat_assignment_renderer import FlatAssignmentRenderer
from harness.submissions.flat_instruction_section_renderer import (
    FlatInstructionSectionRenderer,
)
from harness.submissions.flat_retry_renderer import FlatRetryRenderer
from harness.submissions.flat_step_instruction_grouper import FlatStepInstructionGrouper
from harness.submissions.flat_submission_schema_renderer import (
    FlatSubmissionSchemaRenderer,
)
from harness.submissions.flat_submission_step_renderer import FlatSubmissionStepRenderer
from harness.submissions.shared_step_instruction_renderer import (
    SharedStepInstructionRenderer,
)
from harness.submissions.submission_format_step_renderer import (
    SubmissionFormatStepRenderer,
)
from pipeline.flow_result_renderer_creating import FlowResultRendererCreating
from serialization.json_serializer import JsonSerializer
from solid_coder_config_loader import SolidCoderConfigLoader

"""
solid-name: FlowResultRendererCreator
solid-category: service
solid-description: Creates the configured production flow result renderer.
"""


class FlowResultRendererCreator(FlowResultRendererCreating):
    def __init__(self, completion_wait: bool = False) -> None:
        self._completion_wait = completion_wait

    def create(self) -> FlowResultRendering:
        ready_selector = FirstReadyStepSelector()
        sibling_selector = SiblingBatchStepSelectorFactory().make()
        schemas = AggregateStepSchemaBuilder(
            OutputSpecSchemaSerializer(), StrictObjectSchemaBuilder()
        )
        serializer = JsonSerializer()
        shared_sections = SharedStepInstructionRenderer()
        flat_renderer = FlatSubmissionStepRenderer(
            grouping=FlatStepInstructionGrouper(
                AggregateInstructionGrouper(
                    AuthoredInstructionMatcher(shared_sections),
                    AggregateInstructionGroupFactory(),
                ),
            ),
            sections=FlatInstructionSectionRenderer(
                schema_builder=schemas,
                serializer=serializer,
                instructions=shared_sections,
            ),
            shared_sections=shared_sections,
            assignments=FlatAssignmentRenderer(),
            applicability=AggregateApplicabilityRenderer(),
            schema=FlatSubmissionSchemaRenderer(
                schemas,
                serializer,
            ),
        )
        step_renderer = SubmissionFormatStepRenderer(
            ready_selector=ready_selector,
            sibling_selector=sibling_selector,
            flat_renderer=flat_renderer,
            nested_renderer=StepRenderer(
                ready_step_selector=ready_selector,
                sibling_batch_selector=sibling_selector,
                single_step_renderer=SingleStepRenderer(
                    subagent_delegator=SubagentDelegator(),
                    step_formatter=StepFormatter(),
                ),
                batch_step_renderer=BatchStepRendererFactory().make(),
            ),
        )
        plain_text_renderer = FlowResultRenderer(
            step_renderer=step_renderer,
            terminal_message_resolver=TerminalMessageResolver(),
            retry_renderer=FlatRetryRenderer(flat_renderer),
        )
        plain_text = (
            SolidCoderConfigLoader().load().feature_flags.flow_plain_text_response
        )
        renderer = FlowResultRendererSelector(
            plain_text_renderer=plain_text_renderer,
            json_renderer=FlowResultJsonRenderer(flat_renderer=plain_text_renderer),
        ).select(plain_text)
        if not self._completion_wait:
            return renderer
        wait = (
            TextDelegationWaitResponse(NATIVE_SUBAGENT_COMPLETION_INSTRUCTIONS)
            if plain_text
            else JsonDelegationWaitResponse(loads, serializer)
        )
        return CompletionWaitResultRenderer(renderer, wait.render, replace)
