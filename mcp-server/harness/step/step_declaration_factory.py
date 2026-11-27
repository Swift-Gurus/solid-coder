"""Creates workflow-step declarations from structured input."""

from __future__ import annotations

from harness.condition.condition_parsing import ConditionParsing
from harness.iteration.for_each_declaration_parsing import ForEachDeclarationParsing
from harness.metric.co_located_metric_collection_decoding import (
    CoLocatedMetricCollectionDecoding,
)
from harness.rule.rule_step_contract_resolving import RuleStepContractResolving
from harness.step.operation_step_contract_resolving import (
    OperationStepContractResolving,
)
from harness.step.step_declaration import StepDeclaration
from harness.step.step_declaration_mapping import StepDeclarationMapping
from harness.step.step_presentation_declaration import StepPresentationDeclaration

"""
solid-name: StepDeclarationFactory
solid-category: factory
solid-spec: [SPEC-027, SPEC-030, SPEC-035, SPEC-039]
solid-description: Creates unvalidated workflow-step declarations from structured input.
"""


class StepDeclarationFactory(StepDeclarationMapping):
    def __init__(
        self,
        condition_parser: ConditionParsing,
        for_each_parser: ForEachDeclarationParsing,
        rule_step_contract_resolver: RuleStepContractResolving,
        operation_step_contract_resolver: OperationStepContractResolving,
        co_located_metric_decoder: CoLocatedMetricCollectionDecoding,
    ) -> None:
        self._condition_parser = condition_parser
        self._for_each_parser = for_each_parser
        self._rule_step_contract_resolver = rule_step_contract_resolver
        self._operation_step_contract_resolver = operation_step_contract_resolver
        self._co_located_metric_decoder = co_located_metric_decoder

    def map(self, raw: dict) -> StepDeclaration:
        rule_contract = self._rule_step_contract_resolver.resolve(raw)
        operation_contract = self._operation_step_contract_resolver.resolve(raw)
        outputs = (
            operation_contract.outputs
            if operation_contract.step is not None
            else rule_contract.outputs
        )
        step_id = raw.get("id") or "<unknown>"
        return StepDeclaration(
            id=raw.get("id"),
            type=raw.get("type", "agent"),
            prompt=raw.get("prompt"),
            authored_prompt=raw.get("authored_prompt"),
            presentation=(
                StepPresentationDeclaration.model_validate(raw["presentation"])
                if raw.get("presentation") is not None
                else None
            ),
            depends_on=raw.get("depends_on"),
            outputs=outputs,
            for_each=(
                self._for_each_parser.parse(
                    raw.get("id") or "<unknown>",
                    raw["for_each"],
                )
                if raw.get("for_each") is not None
                else None
            ),
            condition=(
                self._condition_parser.parse(raw["when"])
                if raw.get("when") is not None
                else None
            ),
            mode=raw.get("mode"),
            prompt_file=raw.get("prompt_file"),
            command=raw.get("command"),
            script_file_reference=raw.get("file"),
            script_file=raw.get("script_file"),
            executor=raw.get("executor"),
            args=raw.get("args"),
            timeout_seconds=raw.get("timeout_seconds"),
            max_attempts=raw.get("max_attempts", 3),
            source_file=raw.get("__source_file"),
            metric=rule_contract.metric,
            metric_calculation=rule_contract.metric_calculation,
            assessment=rule_contract.assessment,
            operation=operation_contract.step,
            co_located_metrics=self._co_located_metric_decoder.decode(
                step_id,
                outputs,
                raw.get("metrics"),
            ),
        )
