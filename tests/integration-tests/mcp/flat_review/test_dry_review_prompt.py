import re
import unittest
from pathlib import Path

from flat_review.fixture_factory import FlatReviewFixtureFactory
from flat_review.prompt_verification import FlatReviewPromptVerification

"""
solid-name: TestDryReviewPrompt
solid-category: integration-test
solid-spec: [SPEC-079]
solid-description: Verifies that batched DRY tasks share guidance and preserve target-specific search facts and IDs.
"""


class TestDryReviewPrompt(unittest.TestCase):
    def setUp(self) -> None:
        self.case = FlatReviewFixtureFactory().make(self)
        self.verification = FlatReviewPromptVerification(self)
        self.workflow = (
            Path(__file__).resolve().parents[4]
            / "testSupport/integration-tests/mcp/flat_review/fixtures/fixture-2/workflow.yaml"
        )

    def test_dry_stages_share_guidance_and_keep_each_targets_facts_and_ids(
        self,
    ) -> None:
        started = self.case.start(str(self.workflow))
        terms = self.verification.checklist(
            started["instructions"], "dry/generate_terms"
        )
        self.assertEqual(
            set(terms), {"CatalogOperations", "CatalogService", "CatalogReader"}
        )
        selection = self.case.submit_results(
            started,
            [
                {"id": identity, "result": {"generated_terms": ["catalog"]}}
                for identity, _ in terms.values()
            ],
        )
        prompt = selection["instructions"]
        self.assertEqual(selection["status"], "ready")
        self.assertEqual(prompt.count("Account for every repository candidate"), 1)
        self.assertEqual(prompt.count('"required": ["dispositions"]'), 1)
        selections = self.verification.checklist(prompt, "dry/select_candidates")
        self.assertEqual(selections.keys(), terms.keys())
        self.assertIn(
            "candidate_id: candidate-1\n  unit: CatalogReader",
            selections["CatalogOperations"][1],
        )
        self.assertIn(
            "candidate_id: candidate-1\n  unit: CatalogDisplayBase",
            selections["CatalogService"][1],
        )
        self.assertIn(
            "description: Presents catalog amounts without restricting their sign.",
            selections["CatalogService"][1],
        )
        self.assertIn("/CatalogDisplayBase.swift", selections["CatalogService"][1])

        analysis = self.case.submit_results(
            started,
            [
                {
                    "id": identity,
                    "result": {
                        "dispositions": [
                            {
                                "candidate_id": candidate,
                                "disposition": "REJECT",
                                "reasoning": "The candidate has a different responsibility.",
                                "evidence": unit,
                            }
                            for candidate, unit in re.findall(
                                r"candidate_id: (candidate-\d+)\n  unit: (\S+)", facts
                            )
                        ]
                    },
                }
                for identity, facts in selections.values()
            ],
        )
        prompt = analysis["instructions"]
        self.assertEqual(analysis["status"], "ready")
        self.assertEqual(
            prompt.count(
                "Compare the algorithm separately from its business-domain names."
            ),
            1,
        )
        self.assertEqual(
            prompt.count('"required": ["within_unit_duplicates", "additional_info"]'), 1
        )
        analyses = self.verification.checklist(prompt, "dry/analyze_target_patterns")
        self.assertEqual(analyses.keys(), terms.keys())

        exceptions = self.case.submit_results(
            started,
            [
                {
                    "id": identity,
                    "result": {
                        "within_unit_duplicates": [],
                        "additional_info": {
                            "reasoning": "No duplicated implementation was found in this target.",
                            "evidence": f"ReviewTarget.swift:{target}",
                        },
                    },
                }
                for target, (identity, _) in analyses.items()
            ],
        )
        prompt = exceptions["instructions"]
        self.assertEqual(exceptions["status"], "ready")
        self.assertEqual(prompt.count("Decide whether all apparent DRY findings"), 1)
        self.assertEqual(
            prompt.count('"required": ["is_exception", "additional_info"]'), 1
        )
        classifications = self.verification.checklist(prompt, "dry/classify_exception")
        self.assertEqual(classifications.keys(), terms.keys())

        completed = self.case.submit_results(
            started,
            [
                {
                    "id": identity,
                    "result": {
                        "is_exception": False,
                        "additional_info": {
                            "reasoning": "No applicable DRY exception was found.",
                            "evidence": f"ReviewTarget.swift:{target}",
                        },
                    },
                }
                for target, (identity, _) in classifications.items()
            ],
        )
        self.assertEqual(completed["status"], "done")
