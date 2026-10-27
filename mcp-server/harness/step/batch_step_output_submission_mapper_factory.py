"""Assembles batch output mapping for every presentation mode."""

from harness.aggregate.aggregate_batch_output_submission_mapper import (
    AggregateBatchOutputSubmissionMapper,
)
from harness.aggregate.aggregate_envelope_rejection_renderer import (
    AggregateEnvelopeRejectionRenderer,
)
from harness.aggregate.aggregate_envelope_submission_rejector import (
    AggregateEnvelopeSubmissionRejector,
)
from harness.batch.batch_presentation_capability_registration import (
    BatchPresentationCapabilityRegistration,
)
from harness.batch.batch_presentation_capability_resolver import (
    BatchPresentationCapabilityResolver,
)
from harness.batch.batch_submission_target_resolver import BatchSubmissionTargetResolver
from harness.batch.ordinary_batch_output_submission_mapper import (
    OrdinaryBatchOutputSubmissionMapper,
)
from harness.rule.combined_rule_batch_output_submission_mapper import (
    CombinedRuleBatchOutputSubmissionMapper,
)
from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from harness.step.batch_step_output_submission_mapper import (
    BatchStepOutputSubmissionMapper,
)
from harness.step.batch_step_presentation_mode import BatchStepPresentationMode
from harness.step.rejected_step_output_mapping_builder import (
    RejectedStepOutputMappingBuilder,
)
from harness.step.successful_step_output_mapping_builder import (
    SuccessfulStepOutputMappingBuilder,
)
from harness.submissions.flat_step_output_submission_mapper import (
    FlatStepOutputSubmissionMapper,
)
from harness.submissions.flat_submission_envelope import FlatSubmissionEnvelope

"""
solid-name: BatchStepOutputSubmissionMapperFactory
solid-category: factory
solid-spec: [SPEC-042, SPEC-043]
solid-description: Assembles batch output-submission mapping for every supported presentation mode.
"""


class BatchStepOutputSubmissionMapperFactory:
    def make(self) -> BatchStepOutputSubmissionMapper:
        return BatchStepOutputSubmissionMapper(
            flat_mapper=FlatStepOutputSubmissionMapper(
                PydanticModelDecoder(FlatSubmissionEnvelope)
            ),
            mappers=BatchPresentationCapabilityResolver(
                registrations=[
                    BatchPresentationCapabilityRegistration(
                        mode=BatchStepPresentationMode.ORDINARY,
                        capability=OrdinaryBatchOutputSubmissionMapper(),
                    ),
                    BatchPresentationCapabilityRegistration(
                        mode=BatchStepPresentationMode.COMBINED_RULES,
                        capability=CombinedRuleBatchOutputSubmissionMapper(),
                    ),
                    BatchPresentationCapabilityRegistration(
                        mode=BatchStepPresentationMode.AGGREGATE,
                        capability=AggregateBatchOutputSubmissionMapper(
                            target_resolver=BatchSubmissionTargetResolver(),
                            success_builder=SuccessfulStepOutputMappingBuilder(),
                            envelope_rejector=AggregateEnvelopeSubmissionRejector(
                                rejection_renderer=AggregateEnvelopeRejectionRenderer(),
                                rejection_builder=RejectedStepOutputMappingBuilder(),
                            ),
                        ),
                    ),
                ]
            ),
        )
