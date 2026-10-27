"""Assembles batch rendering for every presentation mode."""

from harness.aggregate.aggregate_batch_step_renderer_factory import (
    AggregateBatchStepRendererFactory,
)
from harness.batch.batch_presentation_capability_registration import (
    BatchPresentationCapabilityRegistration,
)
from harness.batch.batch_presentation_capability_resolver import (
    BatchPresentationCapabilityResolver,
)
from harness.rule.combined_rule_batch_sections_builder import (
    CombinedRuleBatchSectionsBuilder,
)
from harness.rule.combined_rule_batch_step_renderer import (
    CombinedRuleBatchStepRenderer,
)
from harness.step.batch_step_item_renderer import BatchStepItemRenderer
from harness.step.batch_step_presentation_mode import BatchStepPresentationMode
from harness.step.batch_step_renderer import BatchStepRenderer
from harness.step.ordinary_batch_step_renderer import OrdinaryBatchStepRenderer

"""
solid-name: BatchStepRendererFactory
solid-category: factory
solid-spec: [SPEC-042, SPEC-043]
solid-description: Assembles model-facing batch rendering for every supported presentation mode.
"""


class BatchStepRendererFactory:
    def make(self) -> BatchStepRenderer:
        item_renderer = BatchStepItemRenderer()
        return BatchStepRenderer(
            renderers=BatchPresentationCapabilityResolver(
                registrations=[
                    BatchPresentationCapabilityRegistration(
                        mode=BatchStepPresentationMode.ORDINARY,
                        capability=OrdinaryBatchStepRenderer(item_renderer),
                    ),
                    BatchPresentationCapabilityRegistration(
                        mode=BatchStepPresentationMode.COMBINED_RULES,
                        capability=CombinedRuleBatchStepRenderer(
                            sections=CombinedRuleBatchSectionsBuilder(),
                            item_renderer=item_renderer,
                        ),
                    ),
                    BatchPresentationCapabilityRegistration(
                        mode=BatchStepPresentationMode.AGGREGATE,
                        capability=AggregateBatchStepRendererFactory().make(),
                    ),
                ]
            )
        )
