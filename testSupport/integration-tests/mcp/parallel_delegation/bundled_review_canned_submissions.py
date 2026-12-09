"""Provides deterministic submissions for the bundled rules under test."""

"""
solid-name: BundledReviewCannedSubmissions
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Provides repeatable model classifications for bundled workflow parity verification.
"""


class BundledReviewCannedSubmissions:
    def for_step(self, step_id: str) -> dict:
        name = step_id.rsplit(".", 1)[-1]
        actions = [
            {
                "method": "prospectOnly",
                "action": action,
                "is_lifecycle": False,
                "reasoning": "Synthetic observed responsibility.",
                "evidence": "func prospectOnly() {}",
            }
            for action in ("read", "write", "validate", "publish", "collect", "count")
        ]
        return {
            "classify_actions": {
                "actions": actions,
                "exception": {
                    "is_exception": False,
                    "reasoning": "This synthetic unit is not a facade.",
                    "evidence": "struct Twin",
                },
            },
            "classify_variable_usage": {"method_variable_usage": []},
            "classify_stakeholders": {"stakeholders": []},
            "classify_exception": {
                "is_exception": False,
                "additional_info": {
                    "reasoning": "This synthetic unit is not a facade.",
                    "evidence": "struct Twin",
                },
            },
        }[name]
