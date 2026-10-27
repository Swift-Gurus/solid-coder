"""Qualifies authored step conditions at the include boundary."""

from typing import Protocol

from harness.condition.condition_parsing import ConditionParsing
from harness.condition.condition_serializing import ConditionSerializing
from harness.identity.nested_identity_qualifying import NestedIdentityQualifying
from harness.step.step_reference_expression_mapper import StepReferenceExpressionMapping

"""
solid-name: StepConditionQualifying
solid-category: abstraction
solid-description: Contract for qualifying an authored condition's child-local step references during include expansion.
"""


class StepConditionQualifying(Protocol):
    def qualify(
        self, raw: object, alias: str, local_ids: set[str]
    ) -> dict[str, object]: ...


"""
solid-name: StepConditionQualifier
solid-category: boundary
solid-description: Qualifies authored condition step references for their enclosing include scope.
"""


class StepConditionQualifier(StepConditionQualifying):
    def __init__(
        self,
        parser: ConditionParsing,
        mapper: StepReferenceExpressionMapping,
        serializer: ConditionSerializing,
        identity: NestedIdentityQualifying,
    ) -> None:
        self._parser = parser
        self._mapper = mapper
        self._serializer = serializer
        self._identity = identity

    def qualify(
        self, raw: object, alias: str, local_ids: set[str]
    ) -> dict[str, object]:
        identities = {
            name: self._identity.qualify(alias, name, local_ids) for name in local_ids
        }
        condition = self._parser.parse(raw).map_references(self._mapper, identities)
        return self._serializer.serialize(condition)
