import re
import unittest
from pathlib import Path

from flat_review.fixture_factory import FlatReviewFixtureFactory
from flat_review.prompt_verification import FlatReviewPromptVerification

from testSupport.harness.workflow.bundled_review_rule_policy_writer import (
    BundledReviewRulePolicyWriter,
)

"""
solid-name: TestSameNamedDeclarationReview
solid-category: integration-test
solid-spec: [SPEC-079]
solid-description: Verifies the packaged gate addresses each same-named Swift declaration and routes its response to the correct review.
"""


class TestSameNamedDeclarationReview(unittest.TestCase):
    def setUp(self) -> None:
        self.case = FlatReviewFixtureFactory().make(self)
        self.verification = FlatReviewPromptVerification(self)
        repository = Path(__file__).resolve().parents[4]
        target = Path(self.case.parameters["target"]["virtual_path"])
        BundledReviewRulePolicyWriter(repository, target.parents[1]).write_only("lsp")
        source = (
            repository
            / "testSupport/integration-tests/mcp/flat_review/fixtures/fixture-3/ReviewTarget.swift"
        ).read_text()
        self.case.parameters["target"]["text"] = source

    def test_gate_routes_nominal_and_extension_responses_independently(self) -> None:
        started = self.case.start()

        assignments = self.verification.checklist(
            started["instructions"], "lsp/analyze_substitutability"
        )
        nominal = "struct:Profile:6"
        extension = "extension:Profile:10"
        self.assertEqual(set(assignments), {nominal, extension, "ProfileAccess"})
        self.assertIn("Member: load;", assignments[nominal][1])
        self.assertIn("Member: save;", assignments[extension][1])

        reviewed = self.case.submit_results(
            started,
            [
                {
                    "id": assignments[label][0],
                    "result": {
                        "has_inheritance": False,
                        "relationship_terms": [name],
                        "contract_implementations": [
                            {
                                "member": member,
                                "classification": "MEANINGFUL",
                                "evidence": operation,
                            }
                            for operation, member in re.findall(
                                r"Member: (\w+); ID: (\S+);", assignments[label][1]
                            )
                        ],
                    },
                }
                for label, name in (
                    (extension, "Profile"),
                    (nominal, "Profile"),
                    ("ProfileAccess", "ProfileAccess"),
                )
            ],
        )

        self.assertEqual(reviewed["status"], "ready", reviewed.get("error"))
        self.assertEqual(
            self.verification.checklist(
                reviewed["instructions"], "lsp/classify_exception"
            ).keys(),
            assignments.keys(),
        )
