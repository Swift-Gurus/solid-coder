import os
import unittest
from pathlib import Path
from unittest.mock import patch

from _path_bootstrap import ensure_on_path

ensure_on_path(
    Path(__file__).resolve().parents[3] / "mcp-server" / "hooks",
    Path(__file__).resolve().parent,
)

from hooks.write_gate_toggle_runner import WriteGateToggleRunner
from llm_config import LlmConfig
from solid_coder_config import SolidCoderConfig

"""
solid-name: TestWriteReviewToggle
solid-category: unit-test
solid-description: Verifies the code_review_on_write_enabled root toggle decides whether the pre-write gate runs a review, independent of credentials in the environment.
"""


class TestWriteReviewToggle(unittest.TestCase):
    def setUp(self) -> None:
        self.runner = WriteGateToggleRunner()

    def test_allows_without_check_when_disabled(self):
        config = SolidCoderConfig(
            llm=LlmConfig(backend="claude"), code_review_on_write_enabled=False
        )
        code, out, health_check, frontmatter_fix = self.runner.run(config)
        health_check.assert_not_called()
        frontmatter_fix.assert_not_called()
        self.assertEqual((code, out), (0, ""))

    def test_proceeds_when_enabled_for_claude_backend_without_credentials_in_environment(
        self,
    ):
        config = SolidCoderConfig(
            llm=LlmConfig(backend="claude"), code_review_on_write_enabled=True
        )
        with patch.dict(os.environ, {}, clear=True):
            _, _, health_check, _ = self.runner.run(config)
        health_check.assert_called_once()


if __name__ == "__main__":
    unittest.main()
