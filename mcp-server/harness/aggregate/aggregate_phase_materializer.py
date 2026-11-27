"""Materializes planned aggregate phases as original step instances."""

from dataclasses import replace

from harness.aggregate.aggregate_phase import (
    AggregateDeferralReason,
    AggregateExpansion,
    AggregatePhase,
    AggregatePhaseDeferral,
)
from harness.aggregate.aggregate_phase_materializing import AggregatePhaseMaterializing
from harness.expression.interpolator import TemplateRendering
from harness.flow.flow_def import FlowDef
from harness.interpolation.interpolation_error import InterpolationError
from harness.step.authored_step_building import AuthoredStepBuilding
from harness.step.step_instance import StepInstance
from harness.workflow.workflow_run_context import WorkflowRunContext
from harness.workflow.workflow_step_context_resolving import (
    WorkflowStepContextResolving,
)
from harness.workflow.workflow_step_finder import WorkflowStepFinding

"""
solid-name: AggregatePhaseMaterializer
solid-category: service
solid-spec: [SPEC-045]
solid-description: Materializes planned aggregate work with original step identities and typed presentation metadata.
"""


class AggregatePhaseMaterializer(AggregatePhaseMaterializing):
    def __init__(
        self,
        step_finder: WorkflowStepFinding,
        renderer: TemplateRendering,
        context_resolver: WorkflowStepContextResolving,
        authored_steps: AuthoredStepBuilding | None = None,
    ) -> None:
        self._step_finder = step_finder
        self._renderer = renderer
        self._authored_steps = authored_steps
        self._context_resolver = context_resolver

    def materialize(
        self,
        flow: FlowDef,
        phase: AggregatePhase,
        ready: list[StepInstance],
        context: WorkflowRunContext,
    ) -> AggregateExpansion:
        materialized: list[StepInstance] = []
        deferred: set[str] = set()
        deferrals = list(phase.deferrals)
        for step_id in phase.step_ids:
            step = self._step_finder.find(flow, step_id)
            pending = [
                dependency for dependency in step.depends_on if dependency in deferred
            ]
            if pending:
                deferred.add(step_id)
                deferrals.append(
                    AggregatePhaseDeferral(
                        step_id,
                        phase.boundary_id,
                        AggregateDeferralReason.PENDING_VALIDATION,
                        pending,
                    )
                )
                continue
            seeds = [instance for instance in ready if instance.step_id == step_id]
            if not seeds:
                scope_seed = next(
                    (instance for instance in ready if not instance.is_for_each),
                    ready[0],
                )
                item = (
                    scope_seed.workflow_instance.source_item
                    if scope_seed.workflow_instance
                    else None
                )
                step_context = self._context_resolver.resolve(
                    context, step.workflow_instance, item
                )
                try:
                    prompt = self._renderer.render(step.prompt, step_context)
                    authored_prompt = self._renderer.render(
                        step.authored_prompt or step.prompt, step_context
                    )
                    presentation_context = None
                    presentation_target = None
                    presentation_prompt = None
                    if self._authored_steps is not None:
                        authored = self._authored_steps.build(step, step_context)
                        prompt = authored.execution_prompt or prompt
                        authored_prompt = authored.prompt
                        presentation_context = authored.context
                        presentation_target = authored.target
                        presentation_prompt = authored.shared_prompt
                except InterpolationError as error:
                    deferred.add(step_id)
                    deferrals.append(
                        AggregatePhaseDeferral(
                            step_id,
                            phase.boundary_id,
                            AggregateDeferralReason.UNAVAILABLE_RENDER_INPUT,
                            detail=str(error),
                        )
                    )
                    continue
                seeds = [
                    replace(
                        scope_seed,
                        step_id=step_id,
                        instance_id=f"{step_id}-1",
                        item=item,
                        iteration_index=None,
                        prompt=prompt,
                        authored_prompt=authored_prompt,
                        presentation_context=presentation_context,
                        presentation_target=presentation_target,
                        presentation_prompt=presentation_prompt,
                        batch=scope_seed.batch if not scope_seed.is_for_each else None,
                    )
                ]
            materialized.extend(seeds)
        return AggregateExpansion(
            ready=materialized,
            phases=[
                replace(
                    phase,
                    instance_ids=[instance.instance_id for instance in materialized],
                    deferrals=deferrals,
                )
            ],
        )
