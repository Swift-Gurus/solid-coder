"""CLI contract tests for synthesize-scope.py."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[4] / "skills/scope-synthesize/scripts"
) / "synthesize-scope.py"


class ScopeSynthesisCLI(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.output_dir = Path(temp_dir.name)

    def invoke(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def write_input(self, filename, data):
        (self.output_dir / filename).write_text(json.dumps(data), encoding="utf-8")

    def heuristic_input(self, loc=180):
        return {
            "spec_path": "/x",
            "ac_count": 15,
            "screens": 0,
            "predicted_loc": loc,
            "formula": "f",
            "severity": "COMPLIANT",
            "by_story": [],
        }

    def cohesion_input(self, group_count=1, severity="COMPLIANT", groups=None):
        return {
            "spec_path": "/x",
            "group_count": group_count,
            "severity": severity,
            "groups": groups or [],
        }

    def assessment(self, heuristic, cohesion):
        self.write_input("heuristic.json", heuristic)
        self.write_input("cohesion.json", cohesion)
        result = self.invoke(self.output_dir)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(
            (self.output_dir / "scope-assessment.json").read_text(encoding="utf-8")
        )

    def test_assessment_from_heuristic_and_cohesion(self):
        out = self.assessment(self.heuristic_input(loc=200), self.cohesion_input())
        self.assertEqual(out["size"], {"heuristic_loc": 200, "severity": "MINOR"})

    def test_size_thresholds_determine_verdict_with_compliant_cohesion(self):
        for loc, severity, verdict in (
            (0, "COMPLIANT", "compliant"),
            (199, "COMPLIANT", "compliant"),
            (200, "MINOR", "advisory"),
            (400, "MINOR", "advisory"),
            (401, "SEVERE", "needs_split"),
        ):
            with self.subTest(loc=loc):
                out = self.assessment(self.heuristic_input(loc), self.cohesion_input())
                self.assertEqual(out["size"]["severity"], severity)
                self.assertEqual(out["verdict"], verdict)
                self.assertEqual(
                    out["split_recommendation"]["should_split"],
                    verdict == "needs_split",
                )

    def test_minor_cohesion_only_returns_advisory(self):
        groups = [
            {"label": "A", "acs": ["US-1.1"], "shared_signals": ["x", "y"]},
            {"label": "B", "acs": ["US-2.1"], "shared_signals": ["x", "y"]},
        ]
        out = self.assessment(
            self.heuristic_input(),
            self.cohesion_input(group_count=2, severity="MINOR", groups=groups),
        )
        self.assertEqual(out["verdict"], "advisory")

    def test_severe_cohesion_returns_needs_split_with_candidates(self):
        groups = [
            {"label": "Decorator", "acs": ["US-1.1"], "shared_signals": ["x", "y"]},
            {"label": "Policies", "acs": ["US-2.1"], "shared_signals": ["a", "b"]},
            {"label": "Cancel", "acs": ["US-3.1"], "shared_signals": ["c", "d"]},
        ]
        out = self.assessment(
            self.heuristic_input(),
            self.cohesion_input(group_count=3, severity="SEVERE", groups=groups),
        )
        self.assertEqual(out["verdict"], "needs_split")
        self.assertEqual(out["split_recommendation"]["driver"], "cohesion")
        self.assertEqual(len(out["split_recommendation"]["candidate_subtasks"]), 3)
        titles = [c["title"] for c in out["split_recommendation"]["candidate_subtasks"]]
        self.assertEqual(titles, ["Decorator", "Policies", "Cancel"])

    def test_severe_size_with_compliant_cohesion_is_oversized_cohesive(self):
        out = self.assessment(self.heuristic_input(loc=500), self.cohesion_input())
        self.assertEqual(out["verdict"], "needs_split")
        self.assertEqual(out["split_recommendation"]["driver"], "size")
        self.assertEqual(out["split_recommendation"]["candidate_subtasks"], [])

    def test_severe_size_with_minor_cohesion_drives_cohesion(self):
        groups = [
            {"label": "A", "acs": ["US-1.1"], "shared_signals": ["x", "y"]},
            {"label": "B", "acs": ["US-2.1"], "shared_signals": ["x", "y"]},
        ]
        out = self.assessment(
            self.heuristic_input(loc=500),
            self.cohesion_input(group_count=2, severity="MINOR", groups=groups),
        )
        self.assertEqual(out["verdict"], "needs_split")
        self.assertEqual(out["split_recommendation"]["driver"], "cohesion")
        self.assertEqual(len(out["split_recommendation"]["candidate_subtasks"]), 2)

    def test_band_assignment_for_candidates_uses_heuristic_loc(self):
        groups = [
            {"label": "G1", "acs": ["US-1.1"], "shared_signals": ["a", "b"]},
            {"label": "G2", "acs": ["US-2.1"], "shared_signals": ["c", "d"]},
            {"label": "G3", "acs": ["US-3.1"], "shared_signals": ["e", "f"]},
        ]
        cohesion = self.cohesion_input(group_count=3, severity="SEVERE", groups=groups)
        for loc, band in (
            (149, "tiny"),
            (150, "small"),
            (450, "medium"),
            (900, "large"),
        ):
            with self.subTest(loc=loc):
                out = self.assessment(self.heuristic_input(loc), cohesion)
                bands = [
                    candidate["estimated_size_band"]
                    for candidate in out["split_recommendation"]["candidate_subtasks"]
                ]
                self.assertEqual(bands, [band, band, band])

    def test_each_missing_input_exits_non_zero(self):
        for present, data, missing in (
            ("heuristic.json", self.heuristic_input(), "cohesion.json"),
            ("cohesion.json", self.cohesion_input(), "heuristic.json"),
        ):
            with self.subTest(missing=missing):
                self.write_input(present, data)
                result = self.invoke(self.output_dir)
                (self.output_dir / present).unlink()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(missing, result.stderr)

    def test_malformed_json_exits_non_zero(self):
        (self.output_dir / "heuristic.json").write_text("not json", encoding="utf-8")
        self.write_input("cohesion.json", self.cohesion_input())
        result = self.invoke(self.output_dir)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("malformed JSON", result.stderr)

    def test_wrong_arg_count_exits_non_zero(self):
        result = self.invoke()
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
