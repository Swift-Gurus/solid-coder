"""Verifies legacy comparison evidence comes from its executed transcript."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

_HARNESS = Path(__file__).resolve().parents[3] / "testSupport/harness"
if str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))

from legacy_health_comparison.legacy_health_comparison_e2e_live_base import (
    LegacyHealthComparisonE2ELiveBase,
)


class TestLegacyHealthComparisonEvidence(unittest.TestCase):
    def test_checker_failure_preserves_runtime_health_files_and_environment(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifacts = root / "artifacts"
            artifacts.mkdir()
            health = root / "health"
            health.mkdir()
            previous = os.environ.get("CODEX_HOME")
            case = LegacyHealthComparisonE2ELiveBase()
            self.addCleanup(case.doCleanups)

            def fail_check(*args, **kwargs):
                home = Path(os.environ["CODEX_HOME"])
                (home / "log").mkdir()
                (home / "log/startup.log").write_text("partial runtime")
                (home / "auth.json").write_text("never copy credentials")
                output = health / "health-partial"
                output.mkdir()
                (output / "partial.json").write_text("partial review")
                raise RuntimeError("checker failed before submission")

            with (
                patch(
                    "legacy_health_comparison.legacy_health_comparison_e2e_live_base.LiveSessionArtifactDirectoryCreator.create",
                    return_value=artifacts,
                ),
                patch(
                    "legacy_health_comparison.legacy_health_comparison_e2e_live_base.ModelProfileLoader.load",
                    return_value=SimpleNamespace(profile_path=None),
                ),
                patch(
                    "legacy_health_comparison.legacy_health_comparison_e2e_live_base.solid_coder_project_dir",
                    return_value=health,
                ),
                patch.object(case, "_link_auth"),
                patch(
                    "legacy_health_comparison.legacy_health_comparison_e2e_live_base.DirectHealthChecker"
                ) as checker,
            ):
                checker.return_value.check.side_effect = fail_check
                with self.assertRaisesRegex(
                    RuntimeError, "checker failed before submission"
                ):
                    case.test_legacy_health_satisfies_its_live_contract()

            self.assertEqual(
                (artifacts / "codex-runtime/log/startup.log").read_text(),
                "partial runtime",
            )
            self.assertEqual(
                (artifacts / "health-output/partial.json").read_text(), "partial review"
            )
            self.assertTrue((artifacts / "full-run-evidence.json").is_file())
            self.assertFalse((artifacts / "codex-runtime/auth.json").exists())
            self.assertEqual(os.environ.get("CODEX_HOME"), previous)

    def test_hashes_the_exact_executed_health_prompt(self) -> None:
        review_prompt = (
            "# spawned-by: child\n\n"
            "You are a SOLID code quality gate doing a pre-write check.\n"
            "<detection-instructions>executed</detection-instructions>"
        )
        event = {
            "type": "response_item",
            "payload": {
                "type": "message",
                "role": "user",
                "content": [{"type": "input_text", "text": review_prompt}],
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            transcript = Path(directory) / "rollout.jsonl"
            transcript.write_text(json.dumps(event) + "\n", encoding="utf-8")

            digest = LegacyHealthComparisonE2ELiveBase._instruction_hash(transcript)

        self.assertEqual(
            digest,
            hashlib.sha256(review_prompt.encode("utf-8")).hexdigest(),
        )


if __name__ == "__main__":
    unittest.main()
