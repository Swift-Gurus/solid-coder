from harness.aggregate.aggregate_phase_presentation_decorator import (
    AggregatePhasePresentationDecorator,
)
from harness.aggregate.aggregate_step_presentation_builder import (
    AggregateStepPresentationBuilder,
)
from harness.step.authored_step_builder import AuthoredStepBuilder
from harness.step.authored_step_building import AuthoredStepBuilding
from harness.step.step_combined_presentation_checker import (
    StepCombinedPresentationChecker,
)

"""Assembles aggregate ready-step expansion."""

from harness.aggregate.aggregate_phase_materializer import AggregatePhaseMaterializer
from harness.aggregate.aggregate_phase_planner import AggregatePhasePlanner
from harness.aggregate.aggregate_phase_step_collector import AggregatePhaseStepCollector
from harness.aggregate.aggregate_ready_step_expander import AggregateReadyStepExpander
from harness.aggregate.aggregate_step_eligibility_checker import (
    AggregateStepEligibilityChecker,
)
from harness.expression.interpolator import TemplateRendering
from harness.step.step_instance_boundary_resolver import StepInstanceBoundaryResolver
from harness.workflow.workflow_results_visibility_selector import (
    WorkflowResultsVisibilitySelector,
)
from harness.workflow.workflow_step_boundary_resolver import (
    WorkflowStepBoundaryResolver,
)
from harness.workflow.workflow_step_context_resolver import WorkflowStepContextResolver
from harness.workflow.workflow_step_finder import WorkflowStepFinder

"""
solid-name: AggregateReadyStepExpanderFactory
solid-category: factory
solid-spec: [SPEC-045]
solid-description: Assembles aggregate phase planning and original-step instance materialization.
"""


class AggregateReadyStepExpanderFactory:
    def make(
        self,
        renderer: TemplateRendering,
        authored_steps: AuthoredStepBuilding | None = None,
    ) -> AggregateReadyStepExpander:
        step_finder = WorkflowStepFinder()
        boundary_resolver = StepInstanceBoundaryResolver()
        return AggregateReadyStepExpander(
            planner=AggregatePhasePlanner(
                step_finder=step_finder,
                boundary_resolver=boundary_resolver,
                eligibility_checker=AggregateStepEligibilityChecker(),
                step_collector=AggregatePhaseStepCollector(
                    boundary_resolver=WorkflowStepBoundaryResolver(),
                ),
            ),
            boundary_resolver=boundary_resolver,
            materializer=AggregatePhasePresentationDecorator(
                delegate=AggregatePhaseMaterializer(
                    step_finder=step_finder,
                    renderer=renderer,
                    context_resolver=WorkflowStepContextResolver(
                        WorkflowResultsVisibilitySelector()
                    ),
                    authored_steps=authored_steps
                    or AuthoredStepBuilder(renderer, StepCombinedPresentationChecker()),
                ),
                presentation=AggregateStepPresentationBuilder(step_finder),
            ),
        )
