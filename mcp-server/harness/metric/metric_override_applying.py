"""Defines project-policy application to one declared review metric."""

from typing import Protocol

from harness.metric.effective_metric_plan_entry import EffectiveMetricPlanEntry
from harness.metric.metric_declaration import MetricDeclaration
from harness.metric.review_policy_metric_override import ReviewPolicyMetricOverride
from harness.review.review_policy_resolution import ReviewPolicyResolution

"""
solid-name: MetricOverrideApplying
solid-category: abstraction
solid-spec: [SPEC-039]
solid-description: Contract for applying one optional project policy override to one authored metric declaration.
"""


class MetricOverrideApplying(Protocol):
    def apply(
        self,
        metric: MetricDeclaration,
        override: ReviewPolicyMetricOverride | None,
        policy_resolution: ReviewPolicyResolution,
    ) -> EffectiveMetricPlanEntry: ...
