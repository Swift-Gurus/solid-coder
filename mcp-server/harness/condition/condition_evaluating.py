"""Defines typed condition declaration evaluation."""

from __future__ import annotations

from typing import Protocol

from harness.condition.condition_declaration import ConditionDeclaration
from harness.condition.condition_evidence import ConditionEvidence
from harness.condition.condition_runtime import ConditionRuntime
from harness.workflow.workflow_run_context import WorkflowRunContext

"""
solid-name: ConditionEvaluating
solid-category: abstraction
solid-spec: [SPEC-037]
solid-description: Contract for dispatching one typed condition through its comparison runtime.
"""


class ConditionEvaluating(Protocol):
    def evaluate(
        self,
        condition: ConditionDeclaration,
        runtime: ConditionRuntime,
        context: WorkflowRunContext,
    ) -> ConditionEvidence: ...
