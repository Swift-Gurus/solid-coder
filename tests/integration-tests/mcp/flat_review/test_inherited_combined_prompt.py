import re
import shutil
import unittest
from pathlib import Path

import yaml
from flat_review.fixture_factory import FlatReviewFixtureFactory

"""
solid-name: TestInheritedCombinedPrompt
solid-category: integration-test
solid-spec: [SPEC-079]
solid-description: Verifies parent combined presentation supplies a compact checklist for children with optional extra facts.
"""


class TestInheritedCombinedPrompt(unittest.TestCase):
    def setUp(self) -> None:
        self.case = FlatReviewFixtureFactory().make(self)
        self.fixture = (
            Path(__file__).resolve().parents[4]
            / "testSupport/integration-tests/mcp/flat_review/fixtures/fixture-1"
        )
        self.parameters = yaml.safe_load((self.fixture / "parameters.yaml").read_text())
        project = Path(self.case.parameters["target"]["virtual_path"]).parents[1]
        shutil.copytree(
            self.fixture / "child",
            project / ".solid-coder/workflows/inherited-review-child",
        )

    def test_parent_combined_applies_without_a_child_context_marker(self) -> None:
        ready = self._prepare_targets(include_bound_task=False)

        self.assertEqual(ready["status"], "ready")
        text = ready["instructions"]
        identifiers = re.findall(r"\b(a\d+)(?=: target| ·)", text)
        self.assertEqual(len(set(identifiers)), 4)
        for target in self.parameters["targets"]:
            self.assertIn(target["name"], text)
            self.assertIn(target["fact"], text)
        self.assertEqual(
            text.count("Review checklist:"),
            1,
            "Parent combined presentation must compact children without empty context markers",
        )
        self.assertEqual(text.count("Workflow: reviews\n"), 1)
        self.assertEqual(text.count("Review the assigned target."), 1)
        rows = re.findall(
            r"^- \[ \] (a\d+) · ([^\n]+) · reviews/(review|inspect)\n((?:  [^\n]*\n)*)",
            text,
            re.MULTILINE,
        )
        self.assertEqual(len(rows), 4)
        expected = {item["name"]: item["fact"] for item in self.parameters["targets"]}
        for _, target, task, facts in rows:
            if task == "review":
                self.assertEqual(facts, "")
            else:
                self.assertIn(expected[target], facts)
                for other, fact in expected.items():
                    if other != target:
                        self.assertNotIn(fact, facts)

    def test_differing_bound_instructions_preserve_neighboring_shared_guidance(
        self,
    ) -> None:
        ready = self._prepare_targets(include_bound_task=True)

        self.assertEqual(ready["status"], "ready")
        text = ready["instructions"]
        self.assertEqual(
            text.count("Inspect the supplied fact for the assigned target."), 1
        )
        self.assertEqual(text.count('"required": ["evidence"]'), 1)
        self.assertEqual(text.count('"required": ["assessment"]'), 1)

        shared = re.search(
            r"^Instruction (\d+): reviews / inspect$", text, re.MULTILINE
        )
        self.assertIsNotNone(shared)
        rows = re.findall(
            r"^(a\d+): target (\S+); instruction (\d+)\n?((?:  [^\n]*\n)*)",
            text,
            re.MULTILINE,
        )
        self.assertEqual(len(rows), 6)
        self.assertEqual(len({identity for identity, _, _, _ in rows}), 6)
        for target in self.parameters["targets"]:
            name, fact = target["name"], target["fact"]
            self.assertIn(
                (name, shared.group(1), f"  {fact}\n"),
                [(label, number, facts) for _, label, number, facts in rows],
            )
            bound = re.search(
                rf"^Instruction (\d+): reviews / inspect_binding\nReview this specific instruction: {re.escape(fact)}",
                text,
                re.MULTILINE,
            )
            self.assertIsNotNone(bound)
            self.assertTrue(
                any(
                    label == name and number == bound.group(1)
                    for _, label, number, _ in rows
                )
            )

    def _prepare_targets(self, include_bound_task: bool) -> dict:
        started = self.case.start(
            str(self.fixture / "workflow.yaml"),
            {"include_bound_task": include_bound_task},
        )
        prepare = re.search(r"\b(a\d+): target", started["instructions"]).group(1)
        return self.case.submit_results(
            started,
            [{"id": prepare, "result": {"targets": self.parameters["targets"]}}],
        )
