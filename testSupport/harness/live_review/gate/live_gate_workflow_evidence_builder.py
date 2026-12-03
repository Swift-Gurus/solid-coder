from pathlib import Path

from harness.review.review_result import ReviewResult
from source.analysis.provenance.resolved_type_inspections import ResolvedTypeInspections

from testSupport.harness.live_review.gate.live_gate_findings_contracts import (
    LiveGateEvidenceReading,
    LiveGateWorkflowEvidenceBuilding,
)

"""
solid-name: LiveGateWorkflowEvidenceBuilder
solid-category: unit-test
solid-spec: [SPEC-039]
solid-description: Projects saved review metrics and provenance evidence for fixture assertions.
"""


class LiveGateWorkflowEvidenceBuilder(LiveGateWorkflowEvidenceBuilding):
    def __init__(self, reader: LiveGateEvidenceReading) -> None:
        self._reader = reader

    def build(
        self, run_directory: Path, source: str, denial: str, result: ReviewResult
    ) -> dict:
        document = self._reader.read(run_directory, source)
        document["denial"] = denial
        document["rules"] = {}
        document["metrics"] = {}
        for rule in result.rule_results:
            document["rules"].setdefault(rule.workflow_id, {})[
                str(rule.provenance.source_index)
            ] = rule.model_dump(mode="json")
            for metric in rule.metrics:
                identity = f"{rule.workflow_id}:{rule.provenance.source_index}:{metric.metric_id}:{metric.observation_id}"
                document["metrics"][identity] = metric.model_dump(mode="json")
        inspections = [
            inspection
            for event in document["events"]
            if (event["local_step_id"] or event["step_id"])
            == "prepare_type_inspections"
            for inspection in ResolvedTypeInspections.model_validate(
                event["outputs"]
            ).inspections
        ]
        document["inspections"] = {}
        document["inspection_bindings"] = {}
        for inspection in inspections:
            operand = inspection.inspection.operand
            document["inspections"].setdefault(operand, []).append(
                inspection.model_dump(mode="json")
            )
            if inspection.verified:
                document["inspection_bindings"].setdefault(operand, []).append(
                    [
                        role.resolution.model_dump_json(
                            include={"kind", "symbol_id", "identity"}
                        )
                        for role in (inspection.value, inspection.contract)
                    ]
                )
        return document
