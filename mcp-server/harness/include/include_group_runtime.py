"""Carries one runtime-rebased include group and its step templates."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace

from harness.include.include_alias_group import IncludeAliasGroup
from harness.models import StepDef
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping

"""
solid-name: IncludeGroupRuntime
solid-category: model
solid-spec: [SPEC-037]
solid-description: Carries a runtime-qualified nested include group with the templates owned by that exact parent instance.
"""


@dataclass(frozen=True)
class IncludeGroupRuntime:
    group: IncludeAliasGroup
    templates: list[StepDef]

    def map_condition_references(
        self, mapper: StepReferenceExpressionMapping, identities: Mapping[str, str]
    ) -> IncludeGroupRuntime:
        return replace(
            self,
            templates=[
                replace(
                    template,
                    condition=template.condition.map_references(mapper, identities),
                )
                if template.condition is not None
                else template
                for template in self.templates
            ],
        )
