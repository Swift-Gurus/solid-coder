"""Decodes audit metadata from one workflow-defined classification record."""

from collections.abc import Mapping

from findings.metric_additional_info import MetricAdditionalInfo
from harness.serialization.structured_model_decoding import StructuredModelDecoding

"""
solid-name: ClassificationRecordAssessmentDecoder
solid-category: boundary
solid-description: Decodes reasoning and evidence from a classification record while retaining its optional source location.
"""


class ClassificationRecordAssessmentDecoder(
    StructuredModelDecoding[MetricAdditionalInfo | None]
):
    def __init__(
        self, decoder: StructuredModelDecoding[list[MetricAdditionalInfo]]
    ) -> None:
        self._decoder = decoder

    def decode(self, entry: object, description: str) -> MetricAdditionalInfo | None:
        if not isinstance(entry, Mapping):
            return None
        value = entry.get("additional_info")
        if isinstance(entry.get("reasoning"), str) and isinstance(
            entry.get("evidence"), str
        ):
            value = {"reasoning": entry["reasoning"], "evidence": entry["evidence"]}
        if value is None:
            return None
        assessment = self._decoder.decode([value], description)[0]
        location = entry.get("location")
        prefix = f"{location}: " if isinstance(location, str) and location else ""
        return MetricAdditionalInfo(
            reasoning=prefix + assessment.reasoning,
            evidence=prefix + assessment.evidence,
        )
