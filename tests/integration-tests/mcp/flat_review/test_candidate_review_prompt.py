import json
import re
import unittest
from pathlib import Path

import yaml
from flat_review.fixture_factory import FlatReviewFixtureFactory

"""
solid-name: TestCandidateReviewPrompt
solid-category: integration-test
solid-spec: [SPEC-079]
solid-description: Verifies production candidate workflows share their guidance while preserving each candidate's inputs.
"""


class TestCandidateReviewPrompt(unittest.TestCase):
    def setUp(self) -> None:
        self.case = FlatReviewFixtureFactory().make(self)
        self.fixture = (
            Path(__file__).resolve().parents[4]
            / "testSupport/workflows/review/rules/dry/fixtures/candidate-presentation/fixture-1"
        )
        self.parameters = yaml.safe_load((self.fixture / "parameters.yaml").read_text())

    def test_mixed_candidate_batch_shares_classification_guidance(self) -> None:
        response = self.case.client.call(
            "flow_start",
            {
                "flow": str(self.fixture / "workflow.yaml"),
                "params": self.parameters,
                "isolated": True,
            },
        )
        started = self.case.decoder.decode(response["result"], "candidate flow start")
        identity = re.search(r"\b(a\d+): target", started["instructions"]).group(1)

        ready = self.case.submit_results(
            started,
            [{"id": identity, "result": {"candidates": self.parameters["candidates"]}}],
        )

        self.assertEqual(ready["status"], "ready")
        text = ready["instructions"]
        for candidate in self.parameters["candidates"]:
            self.assertIn(candidate["candidate_id"], text)
            self.assertIn(candidate["source"]["path"], text)
            self.assertIn(candidate["source"]["unit"], text)
        self.assertIn("CheckoutService", text)
        self.assertEqual(text.count("Make two independent classifications."), 1)
        self.assertEqual(text.count("Assignments:"), 1)
        self.assertEqual(text.count("Review checklist:"), 1)
        rows = re.findall(
            r"^- \[ \] (a\d+) · CheckoutService · (\S+)\n([\s\S]*?)(?=^- \[ \]|\n\nCall flow_next)",
            text,
            re.MULTILINE,
        )
        self.assertEqual(len(rows), 6)
        for candidate in self.parameters["candidates"]:
            matching = [
                facts
                for _, _, facts in rows
                if f"Candidate ID: {candidate['candidate_id']}\n" in facts
            ]
            self.assertEqual(len(matching), 3)
            for facts in matching:
                self.assertIn(candidate["source"]["path"], facts)
                self.assertIn(candidate["source"]["unit"], facts)
        schema = json.loads(text[text.rfind("\n{") + 1 :])
        definitions = schema["$defs"]
        serialized_contracts = [
            json.dumps(value, sort_keys=True) for value in definitions.values()
        ]
        self.assertEqual(len(serialized_contracts), len(set(serialized_contracts)))
        contracts = {
            name.rsplit("/", 1)[0]: contract for name, contract in definitions.items()
        }
        self.assertEqual(len(contracts), len(definitions))
        self.assertEqual(
            set(contracts),
            {
                "dry_candidates/inspect_candidate",
                "dry_candidates/classify_candidate",
                "relationships/inspect_candidate",
            },
        )
        relationship = contracts["relationships/inspect_candidate"]["properties"]
        self.assertIn("concrete base", relationship["reasoning"]["description"])
        self.assertIn(
            "verification is unavailable", relationship["reasoning"]["description"]
        )
        self.assertIn(
            "selected path and declaration", relationship["evidence"]["description"]
        )
        self.assertIn(
            "guards, guarantees, or invariants", relationship["evidence"]["description"]
        )
