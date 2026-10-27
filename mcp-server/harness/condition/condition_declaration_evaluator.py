"""Dispatches typed workflow condition declarations."""

from __future__ import annotations

from harness.condition.condition_declaration import ConditionDeclaration
from harness.condition.condition_evaluating import ConditionEvaluating
from harness.condition.condition_evidence import ConditionEvidence
from harness.condition.condition_runtime import ConditionRuntime
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: ConditionDeclarationEvaluator
solid-category: service
solid-spec: [SPEC-037]
solid-description: Dispatches a typed condition declaration through its supplied runtime.
"""


class ConditionDeclarationEvaluator(ConditionEvaluating):
    def evaluate(
        self,
        condition: ConditionDeclaration,
        runtime: ConditionRuntime,
        context: WorkflowRunContext,
    ) -> ConditionEvidence:
        return condition.evaluate(runtime, context)
