import re

from flat_review.review_fixture import FlatReviewFixture

"""
solid-name: FlatReviewRetrySubmission
solid-category: unit-test
solid-spec: [SPEC-079]
solid-description: Submits source-backed valid and malformed sibling results using IDs from the current prompt.
"""


class FlatReviewRetrySubmission:
    def __init__(self, case: FlatReviewFixture) -> None:
        self._case = case

    def submit(self, started: dict) -> tuple[dict[str, str], dict]:
        tasks = {
            task: identity
            for identity, task in re.findall(
                r"^- \[ \] (a\d+) · CatalogService · (\S+)$",
                started["instructions"],
                re.MULTILINE,
            )
        }
        identities = {
            "accepted": tasks["lsp/classify_type_inspections"],
            "rejected": tasks["srp/classify_variable_usage"],
            "missing": tasks["srp/classify_stakeholders"],
        }
        remaining = self._case.submit_results(
            started,
            [
                {
                    "id": identities["accepted"],
                    "result": {
                        "classification": "ABSTRACTION_BYPASS",
                        "additional_info": {
                            "reasoning": "The injected abstract store is narrowed to access concrete-only retrieval behavior.",
                            "evidence": "store as? MemoryCatalogStore selects memory.rawValue(for: key).",
                        },
                    },
                },
                {
                    "id": identities["rejected"],
                    "result": {"method_variable_usage": "invalid array"},
                },
            ],
        )
        return identities, remaining
